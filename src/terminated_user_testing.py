
"""
Automated ITGC Testing Tool
Module: Terminated User Access Testing
Author: Samuel Wagner

Purpose:
Identify terminated employees who retain active system access
using synthetic employee and user access records.
"""

from pathlib import Path

import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"


def load_evidence():
    """Load synthetic employee and system access evidence."""

    employees = pd.read_csv(DATA_DIR / "employees.csv")
    user_access = pd.read_csv(DATA_DIR / "user_access.csv")

    return employees, user_access


def test_terminated_users(employees, user_access):
    """Identify terminated employees with active system accounts."""

    merged_data = user_access.merge(
        employees,
        on="employee_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    # Prevent unmatched accounts from being silently ignored.
    if (merged_data["_merge"] != "both").any():
        raise ValueError("Unmatched employee records detected.")

    terminated_users = merged_data[
        merged_data["employment_status"] == "Terminated"
    ]

    exceptions = terminated_users[
        terminated_users["account_status"] == "Active"
    ].copy()

    exceptions["control_result"] = "Exception"

    exceptions["exception_reason"] = (
        "Terminated employee retains active system access"
    )

    exceptions["risk_level"] = exceptions["access_level"].apply(
        lambda level: "High" if level == "Administrator" else "Medium"
    )

    return terminated_users, exceptions


def generate_report(exceptions):
    """Export identified exceptions to a CSV report."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORTS_DIR / "terminated_user_exceptions.csv"

    report_columns = [
        "employee_id",
        "employee_name",
        "department",
        "termination_date",
        "account_id",
        "username",
        "system",
        "access_level",
        "account_status",
        "control_result",
        "exception_reason",
        "risk_level"
    ]

    exceptions[report_columns].to_csv(report_path, index=False)

    return report_path


def main():
    """Execute the terminated user access test."""

    employees, user_access = load_evidence()

    terminated_users, exceptions = test_terminated_users(
        employees, user_access
    )

    report_path = generate_report(exceptions)

    disabled_accounts = (
        terminated_users["account_status"] == "Disabled"
    ).sum()

    print("=" * 60)
    print("AUTOMATED ITGC TESTING TOOL")
    print("Control: Terminated User Access Testing")
    print("=" * 60)

    print(f"Employee records loaded: {len(employees)}")
    print(f"System accounts reviewed: {len(user_access)}")
    print(f"Terminated user accounts: {len(terminated_users)}")
    print(f"Disabled accounts: {disabled_accounts}")
    print(f"Potential exceptions: {len(exceptions)}")

    print("\nIDENTIFIED EXCEPTIONS")
    print("-" * 60)

    if exceptions.empty:
        print("No exceptions identified.")
    else:
        print(
            exceptions[
                [
                    "employee_id",
                    "employee_name",
                    "system",
                    "access_level",
                    "risk_level"
                ]
            ].to_string(index=False)
        )

    print(f"\nReport generated: {report_path.relative_to(BASE_DIR)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
