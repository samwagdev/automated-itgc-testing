"""
Automated ITGC Testing Tool
Module: Termination Timing Testing
Author: Samuel Wagner

Purpose:
Analyze termination notification delays, access removal
delays, and exposure periods using configurable control
thresholds and synthetic audit evidence.
"""

import argparse
import json

from datetime import date
from pathlib import Path

import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CONFIG_DIR = BASE_DIR / "config"
REPORTS_DIR = BASE_DIR / "reports"


def load_evidence():
    """Load employee, account, notification and removal evidence."""

    employees = pd.read_csv(DATA_DIR / "employees.csv")
    accounts = pd.read_csv(DATA_DIR / "user_access.csv")
    notifications = pd.read_csv(
        DATA_DIR / "termination_notifications.csv"
    )
    removals = pd.read_csv(DATA_DIR / "access_removals.csv")

    return employees, accounts, notifications, removals


def load_thresholds():
    """Load configurable control requirements."""

    config_path = CONFIG_DIR / "control_thresholds.json"

    with open(config_path, encoding="utf-8-sig") as file:
        config = json.load(file)

    thresholds = config["terminated_user_access"]

    required_keys = [
        "max_notification_delay_days",
        "max_access_removal_delay_days",
        "max_total_exposure_days"
    ]

    for key in required_keys:
        value = thresholds[key]

        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid threshold: {key}")

    return thresholds


def parse_date(value):
    """Return a valid ISO date or None."""

    if pd.isna(value):
        return None

    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def test_termination_timing(
    employees, accounts, notifications, removals,
    thresholds, as_of
):
    """Evaluate termination timing and potential exceptions."""

    reviewed = accounts.merge(
        employees,
        on="employee_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    if (reviewed["_merge"] != "both").any():
        raise ValueError("Unmatched employee records detected.")

    reviewed = reviewed.drop(columns="_merge")

    if reviewed["account_id"].duplicated().any():
        raise ValueError("Duplicate account records detected.")

    if not notifications["employee_id"].isin(
        employees["employee_id"]
    ).all():
        raise ValueError("Unmatched notification records detected.")

    if not removals["account_id"].isin(accounts["account_id"]).all():
        raise ValueError("Unmatched removal records detected.")

    reviewed = reviewed.merge(
        notifications,
        on="employee_id",
        how="left",
        validate="many_to_one"
    )

    reviewed = reviewed.merge(
        removals,
        on="account_id",
        how="left",
        validate="one_to_one"
    )

    reviewed = reviewed[
        reviewed["employment_status"] == "Terminated"
    ].copy()

    results = []

    for _, row in reviewed.iterrows():

        termination = parse_date(row["termination_date"])
        notification = parse_date(row["it_notification_date"])
        removal = parse_date(row["access_removal_date"])

        notification_delay = None
        removal_delay = None
        days_open = None
        exposure_days = None
        exposure_status = "Unknown"

        findings = []
        evidence_issues = []

        # Validate dates against the evidence snapshot.
        if termination is None or termination > as_of:
            evidence_issues.append(
                "Missing or invalid termination date"
            )
            termination = None

        if notification is None or notification > as_of:
            evidence_issues.append(
                "Missing or invalid IT notification date"
            )
            notification = None

        if removal is not None and removal > as_of:
            evidence_issues.append(
                "Removal date occurs after evidence snapshot"
            )
            removal = None

        # Calculate HR-to-IT notification delay.
        if termination is not None and notification is not None:

            notification_delay = (notification - termination).days

            if notification_delay > thresholds[
                "max_notification_delay_days"
            ]:
                findings.append("Late IT notification")

        # Evaluate accounts that remain active.
        if row["account_status"] == "Active":

            exposure_status = "Ongoing"

            if pd.notna(row["access_removal_date"]):
                evidence_issues.append(
                    "Active account has removal evidence"
                )

            if notification is not None:
                days_open = (as_of - notification).days

                if days_open > thresholds[
                    "max_access_removal_delay_days"
                ]:
                    findings.append("Access removal overdue")

            if termination is not None:
                exposure_days = (as_of - termination).days

        # Evaluate disabled accounts.
        elif row["account_status"] == "Disabled":

            if removal is None:
                evidence_issues.append(
                    "Missing or invalid access removal date"
                )

            else:
                exposure_status = "Completed"

                if notification is not None:

                    removal_delay = (removal - notification).days

                    if removal_delay > thresholds[
                        "max_access_removal_delay_days"
                    ]:
                        findings.append("Late access removal")

                if termination is not None:
                    exposure_days = max(
                        0, (removal - termination).days
                    )

        else:
            evidence_issues.append("Unrecognized account status")

        # Evaluate total exposure.
        if exposure_days is not None:

            if exposure_days > thresholds[
                "max_total_exposure_days"
            ]:
                findings.append("Total exposure threshold exceeded")

        # Assign preliminary control results.
        if findings:
            control_result = "Exception"

        elif evidence_issues:
            control_result = "Needs review"

        elif exposure_status == "Ongoing":
            control_result = "Open - within thresholds"

        else:
            control_result = "Pass"

        risk_level = "None"

        if findings:
            risk_level = (
                "High"
                if row["access_level"] == "Administrator"
                else "Medium"
            )

        results.append({
            "notification_delay_days": notification_delay,
            "removal_delay_days": removal_delay,
            "days_open_since_notification": days_open,
            "total_exposure_days": exposure_days,
            "exposure_status": exposure_status,
            "control_result": control_result,
            "exception_reason": "; ".join(findings),
            "evidence_issues": "; ".join(evidence_issues),
            "risk_level": risk_level
        })

    result_columns = [
        "notification_delay_days",
        "removal_delay_days",
        "days_open_since_notification",
        "total_exposure_days",
        "exposure_status",
        "control_result",
        "exception_reason",
        "evidence_issues",
        "risk_level"
    ]

    for column in result_columns:
        reviewed[column] = [
            result[column] for result in results
        ]

    reviewed["as_of_date"] = as_of.isoformat()

    exceptions = reviewed[
        (reviewed["control_result"] == "Exception")
        | (reviewed["evidence_issues"] != "")
    ].copy()

    return reviewed, exceptions


def generate_reports(reviewed, exceptions):
    """Export complete timing results and potential exceptions."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    results_path = REPORTS_DIR / "termination_timing_results.csv"
    exceptions_path = REPORTS_DIR / "termination_timing_exceptions.csv"

    reviewed.to_csv(results_path, index=False)
    exceptions.to_csv(exceptions_path, index=False)

    return results_path, exceptions_path


def main():
    """Execute the termination timing control test."""

    parser = argparse.ArgumentParser(
        description="Automated termination timing testing"
    )

    parser.add_argument(
        "--as-of",
        required=True,
        type=date.fromisoformat,
        help="Evidence snapshot date (YYYY-MM-DD)"
    )

    args = parser.parse_args()

    employees, accounts, notifications, removals = load_evidence()

    thresholds = load_thresholds()

    reviewed, exceptions = test_termination_timing(
        employees,
        accounts,
        notifications,
        removals,
        thresholds,
        args.as_of
    )

    results_path, exceptions_path = generate_reports(
        reviewed, exceptions
    )

    print("=" * 85)
    print("AUTOMATED ITGC TESTING TOOL")
    print("Control: Termination Timing Testing")
    print("=" * 85)

    print(f"Evidence snapshot date: {args.as_of}")
    print(f"Employee records loaded: {len(employees)}")
    print(f"System accounts reviewed: {len(accounts)}")
    print(f"Terminated user accounts: {len(reviewed)}")

    print("\nCONFIGURED CONTROL THRESHOLDS")
    print("-" * 85)

    print(
        f"Maximum notification delay: "
        f"{thresholds['max_notification_delay_days']} day(s)"
    )

    print(
        f"Maximum removal delay: "
        f"{thresholds['max_access_removal_delay_days']} day(s)"
    )

    print(
        f"Maximum total exposure: "
        f"{thresholds['max_total_exposure_days']} day(s)"
    )

    print("\nTERMINATION TIMING RESULTS")
    print("-" * 85)

    print(
        reviewed[
            [
                "employee_name",
                "notification_delay_days",
                "total_exposure_days",
                "exposure_status",
                "control_result"
            ]
        ].to_string(index=False)
    )

    print(f"\nAccounts requiring review: {len(exceptions)}")

    print(f"\nResults report: {results_path.relative_to(BASE_DIR)}")
    print(f"Exception report: {exceptions_path.relative_to(BASE_DIR)}")

    print("=" * 85)


if __name__ == "__main__":
    main()