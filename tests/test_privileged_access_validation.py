"""
Automated ITGC Testing Tool
Test Suite: Privileged Access Evidence Validation
Author: Samuel Wagner

Purpose:
Validate population reconciliation, discrepancy detection,
reference evidence integrity and reconciliation coverage.
"""

from datetime import date

import pandas as pd
import pytest

from src.privileged_access_validation import (
    load_evidence,
    validate_privileged_population,
)


AS_OF = date(2026, 12, 14)


def create_evidence():
    """Create matching synthetic privileged account populations."""

    accounts = pd.DataFrame([
        {
            "account_id": "ACC001",
            "username": "admin_one",
            "system": "Active Directory",
            "access_level": "Administrator",
            "account_status": "Active"
        },
        {
            "account_id": "ACC002",
            "username": "admin_two",
            "system": "Active Directory",
            "access_level": "Administrator",
            "account_status": "Active"
        }
    ])

    reference = accounts[
        ["account_id", "username", "system"]
    ].copy()

    reference["evidence_source"] = "Simulated Directory Export"
    reference["snapshot_date"] = "2026-12-14"

    return accounts, reference


def test_complete_population():
    """Matching populations should reconcile successfully."""

    accounts, reference = create_evidence()

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert len(results) == 2
    assert discrepancies.empty
    assert summary["matched_accounts"] == 2
    assert summary["coverage_percentage"] == 100.0
    assert summary["validation_status"] == "NO DISCREPANCIES IDENTIFIED"


def test_missing_original_account():
    """Accounts omitted from the original listing should be identified."""

    accounts, reference = create_evidence()

    accounts = accounts.iloc[:1]

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert len(discrepancies) == 1
    assert summary["coverage_percentage"] == 50.0
    assert discrepancies.iloc[0]["account_id"] == "ACC002"
    assert discrepancies.iloc[0]["reconciliation_result"] == (
        "Missing from original privileged listing"
    )


def test_missing_reference_account():
    """Unexpected original accounts should require investigation."""

    accounts, reference = create_evidence()

    reference = reference.iloc[:1]

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert len(discrepancies) == 1
    assert summary["coverage_percentage"] == 100.0
    assert summary["validation_status"] == "REVIEW REQUIRED"
    assert discrepancies.iloc[0]["reconciliation_result"] == (
        "Missing from reference listing"
    )


def test_username_mismatch():
    """Different usernames for the same account should be flagged."""

    accounts, reference = create_evidence()

    reference.loc[0, "username"] = "different_admin"

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert len(discrepancies) == 1
    assert discrepancies.iloc[0]["reconciliation_result"] == (
        "Username mismatch"
    )
    assert summary["coverage_percentage"] == 50.0


def test_username_case_insensitivity():
    """Username capitalization should not create false discrepancies."""

    accounts, reference = create_evidence()

    reference.loc[0, "username"] = "ADMIN_ONE"

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert discrepancies.empty
    assert summary["coverage_percentage"] == 100.0


def test_duplicate_original_accounts():
    """Duplicate original account identifiers should raise an error."""

    accounts, reference = create_evidence()

    accounts = pd.concat(
        [accounts, accounts.iloc[:1]],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate accounts"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_duplicate_reference_accounts():
    """Duplicate reference account identifiers should raise an error."""

    accounts, reference = create_evidence()

    reference = pd.concat(
        [reference, reference.iloc[:1]],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate accounts"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_snapshot_date_mismatch():
    """Reference evidence must match the selected snapshot date."""

    accounts, reference = create_evidence()

    reference.loc[0, "snapshot_date"] = "2026-12-13"

    with pytest.raises(ValueError, match="snapshot date mismatch"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_missing_evidence_source():
    """Reference evidence must contain source information."""

    accounts, reference = create_evidence()

    reference.loc[0, "evidence_source"] = None

    with pytest.raises(ValueError, match="Missing values"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_empty_reference_population():
    """Empty reference populations must not produce false assurance."""

    accounts, reference = create_evidence()

    reference = reference.iloc[0:0]

    with pytest.raises(ValueError, match="population is empty"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_out_of_scope_system():
    """Reference evidence must remain within the selected system scope."""

    accounts, reference = create_evidence()

    reference.loc[0, "system"] = "ERP"

    with pytest.raises(ValueError, match="out-of-scope systems"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_inconsistent_evidence_sources():
    """Inconsistent reference source labels should raise an error."""

    accounts, reference = create_evidence()

    reference.loc[0, "evidence_source"] = "Different Export"

    with pytest.raises(ValueError, match="Inconsistent reference"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_non_privileged_and_disabled_accounts():
    """Standard and disabled accounts should be excluded."""

    accounts, reference = create_evidence()

    additional_accounts = pd.DataFrame([
        {
            "account_id": "ACC003",
            "username": "standard_user",
            "system": "Active Directory",
            "access_level": "Standard",
            "account_status": "Active"
        },
        {
            "account_id": "ACC004",
            "username": "disabled_admin",
            "system": "Active Directory",
            "access_level": "Administrator",
            "account_status": "Disabled"
        }
    ])

    accounts = pd.concat(
        [accounts, additional_accounts],
        ignore_index=True
    )

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert summary["original_accounts"] == 2
    assert discrepancies.empty


def test_missing_required_column():
    """Missing required evidence fields should raise an error."""

    accounts, reference = create_evidence()

    reference = reference.drop(columns=["username"])

    with pytest.raises(ValueError, match="Missing columns"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_unrecognized_account_status():
    """Unexpected account statuses must not be silently ignored."""

    accounts, reference = create_evidence()

    accounts.loc[0, "account_status"] = "Unknown"

    with pytest.raises(ValueError, match="Unrecognized account status"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_unrecognized_access_level():
    """Unexpected access levels must not be silently ignored."""

    accounts, reference = create_evidence()

    accounts.loc[0, "access_level"] = "Unknown"

    with pytest.raises(ValueError, match="Unrecognized access level"):
        validate_privileged_population(
            accounts, reference, AS_OF
        )


def test_complete_synthetic_dataset():
    """Validate reconciliation against the demonstration dataset."""

    accounts, reference = load_evidence()

    results, discrepancies, summary = validate_privileged_population(
        accounts, reference, AS_OF
    )

    assert summary["original_accounts"] == 3
    assert summary["reference_accounts"] == 4
    assert summary["matched_accounts"] == 3
    assert summary["discrepancies"] == 1
    assert summary["coverage_percentage"] == 75.0
    assert summary["validation_status"] == "REVIEW REQUIRED"

    assert discrepancies.iloc[0]["account_id"] == "ACC011"
    assert discrepancies.iloc[0]["reference_username"] == "svc_backup"