"""
Automated ITGC Testing Tool
Test Suite: Termination Timing Testing
Author: Samuel Wagner

Purpose:
Validate termination timing calculations, configurable
control thresholds, exception detection and evidence integrity.
"""

from datetime import date

import pandas as pd
import pytest

from src.termination_timing_testing import (
    load_evidence,
    load_thresholds,
    test_termination_timing as run_control_test,
)


AS_OF = date(2026, 12, 14)

THRESHOLDS = {
    "max_notification_delay_days": 1,
    "max_access_removal_delay_days": 1,
    "max_total_exposure_days": 2
}


def create_evidence(
    notification_date="2026-12-11",
    removal_date="2026-12-12",
    account_status="Disabled"
):
    """Create synthetic evidence for individual test scenarios."""

    employees = pd.DataFrame([
        {
            "employee_id": "EMP001",
            "employee_name": "Test Employee",
            "department": "IT",
            "employment_status": "Terminated",
            "termination_date": "2026-12-10"
        }
    ])

    accounts = pd.DataFrame([
        {
            "account_id": "ACC001",
            "employee_id": "EMP001",
            "username": "testuser",
            "system": "Active Directory",
            "access_level": "Administrator",
            "account_status": account_status
        }
    ])

    notifications = pd.DataFrame([
        {
            "notification_id": "NTF001",
            "employee_id": "EMP001",
            "it_notification_date": notification_date
        }
    ])

    removals = pd.DataFrame([
        {
            "removal_id": "REM001",
            "account_id": "ACC001",
            "access_removal_date": removal_date
        }
    ])

    if notification_date is None:
        notifications = notifications.iloc[0:0]

    if removal_date is None:
        removals = removals.iloc[0:0]

    return employees, accounts, notifications, removals


def run_scenario(
    notification_date="2026-12-11",
    removal_date="2026-12-12",
    account_status="Disabled",
    thresholds=None,
    as_of=AS_OF
):
    """Execute an individual synthetic testing scenario."""

    evidence = create_evidence(
        notification_date,
        removal_date,
        account_status
    )

    if thresholds is None:
        thresholds = THRESHOLDS.copy()

    return run_control_test(
        *evidence,
        thresholds,
        as_of
    )


def test_timely_removal():
    """Removal within all thresholds should pass."""

    reviewed, exceptions = run_scenario()

    result = reviewed.iloc[0]

    assert result["notification_delay_days"] == 1
    assert result["removal_delay_days"] == 1
    assert result["total_exposure_days"] == 2
    assert result["control_result"] == "Pass"
    assert exceptions.empty


def test_late_notification():
    """Late IT notification should be identified separately."""

    reviewed, exceptions = run_scenario(
        notification_date="2026-12-13",
        removal_date="2026-12-14"
    )

    assert len(exceptions) == 1
    assert reviewed.iloc[0]["notification_delay_days"] == 3
    assert "Late IT notification" in exceptions.iloc[0]["exception_reason"]


def test_late_access_removal():
    """Disabled accounts may still represent exceptions."""

    reviewed, exceptions = run_scenario(
        notification_date="2026-12-10",
        removal_date="2026-12-14"
    )

    result = reviewed.iloc[0]

    assert result["removal_delay_days"] == 4
    assert result["total_exposure_days"] == 4
    assert result["exposure_status"] == "Completed"
    assert len(exceptions) == 1
    assert "Late access removal" in result["exception_reason"]


def test_ongoing_exposure():
    """Active accounts should use the evidence snapshot date."""

    reviewed, exceptions = run_scenario(
        removal_date=None,
        account_status="Active"
    )

    result = reviewed.iloc[0]

    assert result["days_open_since_notification"] == 3
    assert result["total_exposure_days"] == 4
    assert result["exposure_status"] == "Ongoing"
    assert pd.isna(result["removal_delay_days"])
    assert len(exceptions) == 1


def test_open_account_within_thresholds():
    """An open account within thresholds should remain under monitoring."""

    reviewed, exceptions = run_scenario(
        removal_date=None,
        account_status="Active",
        as_of=date(2026, 12, 11)
    )

    assert reviewed.iloc[0]["control_result"] == "Open - within thresholds"
    assert exceptions.empty


def test_early_notification():
    """Notification before termination should not be considered late."""

    reviewed, exceptions = run_scenario(
        notification_date="2026-12-09",
        removal_date="2026-12-10"
    )

    assert reviewed.iloc[0]["notification_delay_days"] == -1
    assert reviewed.iloc[0]["total_exposure_days"] == 0
    assert exceptions.empty


def test_removal_before_termination():
    """Removal before termination should produce zero post-termination exposure."""

    reviewed, exceptions = run_scenario(
        notification_date="2026-12-08",
        removal_date="2026-12-09"
    )

    assert reviewed.iloc[0]["total_exposure_days"] == 0
    assert exceptions.empty


def test_missing_notification():
    """Missing notification evidence should require review."""

    reviewed, exceptions = run_scenario(
        notification_date=None
    )

    assert len(exceptions) == 1
    assert "Missing or invalid IT notification date" in reviewed.iloc[0]["evidence_issues"]


def test_missing_removal_date():
    """Disabled accounts without removal evidence should require review."""

    reviewed, exceptions = run_scenario(
        removal_date=None
    )

    result = reviewed.iloc[0]

    assert result["control_result"] == "Needs review"
    assert pd.isna(result["total_exposure_days"])
    assert len(exceptions) == 1


def test_invalid_removal_date():
    """Invalid removal dates should be identified."""

    reviewed, exceptions = run_scenario(
        removal_date="invalid"
    )

    assert len(exceptions) == 1
    assert "Missing or invalid access removal date" in reviewed.iloc[0]["evidence_issues"]


def test_conflicting_removal_evidence():
    """Active accounts with removal evidence should require review."""

    reviewed, exceptions = run_scenario(
        account_status="Active"
    )

    assert len(exceptions) == 1
    assert "Active account has removal evidence" in reviewed.iloc[0]["evidence_issues"]


def test_configurable_thresholds():
    """Changing thresholds should change control results."""

    relaxed_thresholds = {
        "max_notification_delay_days": 3,
        "max_access_removal_delay_days": 3,
        "max_total_exposure_days": 6
    }

    reviewed, exceptions = run_scenario(
        notification_date="2026-12-12",
        removal_date="2026-12-14",
        thresholds=relaxed_thresholds
    )

    assert reviewed.iloc[0]["control_result"] == "Pass"
    assert exceptions.empty


def test_duplicate_notifications():
    """Duplicate notification records should raise a validation error."""

    employees, accounts, notifications, removals = create_evidence()

    notifications = pd.concat(
        [notifications, notifications],
        ignore_index=True
    )

    with pytest.raises(pd.errors.MergeError):
        run_control_test(
            employees, accounts, notifications,
            removals, THRESHOLDS, AS_OF
        )


def test_duplicate_removals():
    """Duplicate removal records should raise a validation error."""

    employees, accounts, notifications, removals = create_evidence()

    removals = pd.concat(
        [removals, removals],
        ignore_index=True
    )

    with pytest.raises(pd.errors.MergeError):
        run_control_test(
            employees, accounts, notifications,
            removals, THRESHOLDS, AS_OF
        )


def test_unmatched_removal():
    """Removal records without matching accounts should raise an error."""

    employees, accounts, notifications, removals = create_evidence()

    removals.loc[0, "account_id"] = "ACC999"

    with pytest.raises(ValueError, match="Unmatched removal"):
        run_control_test(
            employees, accounts, notifications,
            removals, THRESHOLDS, AS_OF
        )


def test_complete_synthetic_dataset():
    """Validate the complete demonstration dataset."""

    evidence = load_evidence()
    thresholds = load_thresholds()

    reviewed, exceptions = run_control_test(
        *evidence,
        thresholds,
        AS_OF
    )

    assert len(reviewed) == 4
    assert len(exceptions) == 4

    assert (reviewed["exposure_status"] == "Ongoing").sum() == 3
    assert (reviewed["exposure_status"] == "Completed").sum() == 1

    expected_exposure = {
        "ACC003": 29,
        "ACC005": 4,
        "ACC007": 13,
        "ACC009": 9
    }

    actual_exposure = reviewed.set_index(
        "account_id"
    )["total_exposure_days"].to_dict()

    assert actual_exposure == expected_exposure