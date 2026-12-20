"""
Automated ITGC Testing Tool
Module: Privileged Access Testing
Author: Samuel Wagner

Purpose:
Identify active privileged accounts without documented
access authorization using synthetic audit evidence.
"""

from pathlib import Path

import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"


def load_evidence():
    """Load synthetic employee, access and approval evidence."""

    employees = pd.read_csv(DATA_DIR / "employees.csv")
    user_access = pd.read_csv(DATA_DIR / "user_access.csv")
    approvals = pd.read_csv(DATA_DIR / "access_approvals.csv")

    return employees, user_access, approvals


def test_privileged_access(employees, user_access, approvals):
    """Identify privileged accounts without documented approval."""

    # Identify active administrator accounts.
    privileged_accounts = user_access[
        (user_access["access_level"] == "Administrator")
        & (user_access["account_status"] == "Active")
    ].copy()

    # Match privileged accounts with employee records.
    privileged_accounts = privileged_accounts.merge(
        employees,
        on="employee_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    if (privileged_accounts["_merge"] != "both").any():
        raise ValueError("Unmatched employee records detected.")

    privileged_accounts = privileged_accounts.drop(columns="_merge")

    # Match privileged accounts with approval evidence.
    reviewed_accounts = privileged_accounts.merge(
        approvals,
        on="account_id",
        how="left",
        validate="one_to_one",
        indicator=True
    )

    def evaluate_approval(row):
        if row["_merge"] == "left_only":
            return "Missing access approval"

        if pd.isna(row["approval_status"]):
            return "Missing approval status"

        if row["approval_status"] != "Approved":
            return "Access approval not approved"

        if pd.isna(row["approver"]) or not str(row["approver"]).strip():
            return "Missing approver information"

        if pd.isna(pd.to_datetime(row["approval_date"], errors="coerce")):
            return "Missing or invalid approval date"

        return "None"

    reviewed_accounts["exception_reason"] = [
        evaluate_approval(row)
        for _, row in reviewed_accounts.iterrows()
    ]

    # Identify accounts that failed the control test.
    exceptions = reviewed_accounts[
        reviewed_accounts["exception_reason"] != "None"
    ].copy()

    exceptions["control_result"] = "Exception"
    exceptions["risk_level"] = "High"

    return reviewed_accounts, exceptions


def generate_report(exceptions):
    """Export privileged access exceptions to a CSV report."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORTS_DIR / "privileged_access_exceptions.csv"

    report_columns = [
        "employee_id",
        "employee_name",
        "department",
        "account_id",
        "username",
        "system",
        "access_level",
        "account_status",
        "approval_id",
        "approver",
        "approval_date",
        "approval_status",
        "control_result",
        "exception_reason",
        "risk_level"
    ]

    exceptions[report_columns].to_csv(report_path, index=False)

    return report_path


def main():
    """Execute the privileged access control test."""

    employees, user_access, approvals = load_evidence()

    reviewed_accounts, exceptions = test_privileged_access(
        employees, user_access, approvals
    )

    report_path = generate_report(exceptions)

    print("=" * 70)
    print("AUTOMATED ITGC TESTING TOOL")
    print("Control: Privileged Access Testing")
    print("=" * 70)

    print(f"Employee records loaded: {len(employees)}")
    print(f"System accounts reviewed: {len(user_access)}")
    print(f"Approval records loaded: {len(approvals)}")
    print(f"Active privileged accounts: {len(reviewed_accounts)}")
    print(f"Accounts passed: {len(reviewed_accounts) - len(exceptions)}")
    print(f"Potential exceptions: {len(exceptions)}")

    print("\nIDENTIFIED EXCEPTIONS")
    print("-" * 70)

    if exceptions.empty:
        print("No exceptions identified.")
    else:
        print(
            exceptions[
                [
                    "employee_name",
                    "system",
                    "exception_reason",
                    "risk_level"
                ]
            ].to_string(index=False)
        )

    print(f"\nReport generated: {report_path.relative_to(BASE_DIR)}")
    print("=" * 70)


if __name__ == "__main__":
    main()