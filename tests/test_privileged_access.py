"""
Automated ITGC Testing Tool
Test Suite: Privileged Access Testing
Author: Samuel Wagner

Purpose:
Validate privileged access authorization, exception
detection and evidence integrity using synthetic data.
"""

import pandas as pd
import pytest

from src.privileged_access_testing import (
    load_evidence,
    test_privileged_access as run_control_test,
)


def create_employee():
    return pd.DataFrame([
        {
            "employee_id": "EMP001",
            "employee_name": "Test Employee",
            "department": "IT",
            "employment_status": "Active",
            "termination_date": None
        }
    ])


def create_account(access_level="Administrator", status="Active"):
    return pd.DataFrame([
        {
            "account_id": "ACC001",
            "employee_id": "EMP001",
            "username": "testuser",
            "system": "Active Directory",
            "access_level": access_level,
            "account_status": status
        }
    ])


def create_approval(status="Approved"):
    return pd.DataFrame([
        {
            "approval_id": "APR001",
            "account_id": "ACC001",
            "approver": "IT Security Manager",
            "approval_date": "2026-06-15",
            "approval_status": status
        }
    ])


def test_valid_approval():
    """Properly approved administrator accounts should pass."""

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(),
        create_approval()
    )

    assert len(reviewed) == 1
    assert exceptions.empty


def test_missing_approval():
    """Missing approval evidence should create an exception."""

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(),
        create_approval().iloc[0:0]
    )

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["exception_reason"] == "Missing access approval"
    assert exceptions.iloc[0]["risk_level"] == "High"


def test_pending_approval():
    """Pending approval should create an exception."""

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(),
        create_approval("Pending")
    )

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["exception_reason"] == "Access approval not approved"


def test_disabled_account():
    """Disabled administrator accounts should be excluded."""

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(status="Disabled"),
        create_approval()
    )

    assert reviewed.empty
    assert exceptions.empty


def test_standard_account():
    """Standard accounts should be excluded."""

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(access_level="Standard"),
        create_approval()
    )

    assert reviewed.empty
    assert exceptions.empty


def test_missing_approver():
    """Missing approver information should create an exception."""

    approvals = create_approval()
    approvals.loc[0, "approver"] = None

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(),
        approvals
    )

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["exception_reason"] == "Missing approver information"


def test_invalid_approval_date():
    """Invalid approval dates should create an exception."""

    approvals = create_approval()
    approvals.loc[0, "approval_date"] = "invalid"

    reviewed, exceptions = run_control_test(
        create_employee(),
        create_account(),
        approvals
    )

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["exception_reason"] == "Missing or invalid approval date"


def test_duplicate_approvals():
    """Duplicate approval records should raise a validation error."""

    approvals = create_approval()

    approvals = pd.concat(
        [approvals, approvals],
        ignore_index=True
    )

    with pytest.raises(pd.errors.MergeError):
        run_control_test(
            create_employee(),
            create_account(),
            approvals
        )


def test_unmatched_employee():
    """Unmatched employee records should raise a validation error."""

    accounts = create_account()
    accounts.loc[0, "employee_id"] = "EMP999"

    with pytest.raises(ValueError, match="Unmatched"):
        run_control_test(
            create_employee(),
            accounts,
            create_approval()
        )


def test_complete_synthetic_dataset():
    """Validate results against the complete demonstration dataset."""

    employees, accounts, approvals = load_evidence()

    reviewed, exceptions = run_control_test(
        employees, accounts, approvals
    )

    assert len(reviewed) == 3
    assert len(exceptions) == 2

    assert set(exceptions["account_id"]) == {
        "ACC006", "ACC009"
    }

    assert (exceptions["risk_level"] == "High").sum() == 2