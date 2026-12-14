
"""
Automated ITGC Testing Tool
Test Suite: Terminated User Access Testing
Author: Samuel Wagner

Purpose:
Validate exception detection, risk classification,
and evidence integrity using synthetic data.
"""

import pandas as pd
import pytest

from src.terminated_user_testing import (
    load_evidence,
    test_terminated_users as run_control_test,
)


def create_employee(status="Terminated"):
    """Create a synthetic employee record."""

    return pd.DataFrame([
        {
            "employee_id": "EMP001",
            "employee_name": "Test Employee",
            "department": "IT",
            "employment_status": status,
            "termination_date": (
                "2026-12-01" if status == "Terminated" else None
            ),
        }
    ])


def create_account(status="Active", access="Standard"):
    """Create a synthetic system access record."""

    return pd.DataFrame([
        {
            "account_id": "ACC001",
            "employee_id": "EMP001",
            "username": "testuser",
            "system": "ERP",
            "access_level": access,
            "account_status": status,
        }
    ])


def test_terminated_employee_active_account():
    """Terminated employees with active access are flagged."""

    employees = create_employee()
    accounts = create_account()

    _, exceptions = run_control_test(employees, accounts)

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["risk_level"] == "Medium"


def test_terminated_employee_disabled_account():
    """Disabled accounts should not create exceptions."""

    employees = create_employee()
    accounts = create_account(status="Disabled")

    _, exceptions = run_control_test(employees, accounts)

    assert exceptions.empty


def test_active_employee_active_account():
    """Active employees should not create termination exceptions."""

    employees = create_employee(status="Active")
    accounts = create_account()

    _, exceptions = run_control_test(employees, accounts)

    assert exceptions.empty


def test_terminated_administrator_high_risk():
    """Active administrator access receives high risk classification."""

    employees = create_employee()
    accounts = create_account(access="Administrator")

    _, exceptions = run_control_test(employees, accounts)

    assert len(exceptions) == 1
    assert exceptions.iloc[0]["risk_level"] == "High"


def test_unmatched_employee_record():
    """Unmatched system accounts must raise a validation error."""

    employees = create_employee()
    accounts = create_account()

    accounts.loc[0, "employee_id"] = "EMP999"

    with pytest.raises(ValueError, match="Unmatched"):
        run_control_test(employees, accounts)


def test_duplicate_employee_records():
    """Duplicate employee identifiers must raise a merge error."""

    employees = create_employee()
    employees = pd.concat(
        [employees, employees],
        ignore_index=True
    )

    accounts = create_account()

    with pytest.raises(pd.errors.MergeError):
        run_control_test(employees, accounts)


def test_complete_synthetic_dataset():
    """Validate results against the complete demonstration dataset."""

    employees, accounts = load_evidence()

    terminated_users, exceptions = run_control_test(
        employees, accounts
    )

    assert len(employees) == 10
    assert len(accounts) == 10
    assert len(terminated_users) == 4
    assert len(exceptions) == 3

    assert set(exceptions["employee_id"]) == {
        "EMP003", "EMP007", "EMP009"
    }

    assert (exceptions["risk_level"] == "High").sum() == 1
    assert (exceptions["risk_level"] == "Medium").sum() == 2
