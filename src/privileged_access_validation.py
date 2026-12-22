"""
Automated ITGC Testing Tool
Module: Privileged Access Evidence Validation
Author: Samuel Wagner

Purpose:
Reconcile privileged account populations against an
independent synthetic reference dataset and identify
potential evidence completeness issues.
"""

import argparse

from datetime import date
from pathlib import Path

import pandas as pd


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

SYSTEM_SCOPE = "Active Directory"


def load_evidence():
    """Load the original listing and synthetic reference evidence."""

    user_access = pd.read_csv(DATA_DIR / "user_access.csv")

    reference = pd.read_csv(
        DATA_DIR / "privileged_access_reference.csv"
    )

    return user_access, reference


def validate_required_fields(data, columns, source):
    """Prevent missing or blank evidence fields from being ignored."""

    missing_columns = set(columns) - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"{source}: Missing columns {sorted(missing_columns)}"
        )

    for column in columns:

        values = data[column].astype("string")

        if values.isna().any() or values.str.strip().eq("").any():
            raise ValueError(
                f"{source}: Missing values in {column}"
            )


def validate_privileged_population(user_access, reference, as_of):
    """Reconcile active privileged accounts against reference evidence."""

    validate_required_fields(
        user_access,
        [
            "account_id",
            "username",
            "system",
            "access_level",
            "account_status"
        ],
        "Original access listing"
    )

    validate_required_fields(
        reference,
        [
            "account_id",
            "username",
            "system",
            "evidence_source",
            "snapshot_date"
        ],
        "Reference evidence"
    )

    if reference.empty:
        raise ValueError("Reference evidence population is empty.")

    if not reference["system"].eq(SYSTEM_SCOPE).all():
        raise ValueError("Reference evidence contains out-of-scope systems.")

    if not reference["snapshot_date"].eq(as_of.isoformat()).all():
        raise ValueError("Reference evidence snapshot date mismatch.")

    if reference["evidence_source"].nunique() != 1:
        raise ValueError("Inconsistent reference evidence sources.")

    # Limit the original population to Active Directory.
    scoped_accounts = user_access[
        user_access["system"] == SYSTEM_SCOPE
    ].copy()

    if scoped_accounts["account_id"].duplicated().any():
        raise ValueError("Duplicate accounts in original access listing.")

    if reference["account_id"].duplicated().any():
        raise ValueError("Duplicate accounts in reference evidence.")

    if not scoped_accounts["account_status"].isin(
        ["Active", "Disabled"]
    ).all():
        raise ValueError("Unrecognized account status.")

    if not scoped_accounts["access_level"].isin(
        ["Standard", "Administrator"]
    ).all():
        raise ValueError("Unrecognized access level.")

    # Identify active administrator accounts.
    privileged_accounts = scoped_accounts[
        (scoped_accounts["access_level"] == "Administrator")
        & (scoped_accounts["account_status"] == "Active")
    ].copy()

    original = privileged_accounts[
        ["account_id", "username", "system"]
    ].rename(
        columns={"username": "original_username"}
    )

    reference = reference.rename(
        columns={"username": "reference_username"}
    )

    # Preserve records appearing in either evidence source.
    reconciled = original.merge(
        reference,
        on=["account_id", "system"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    reconciled["reconciliation_result"] = "Matched"

    reconciled.loc[
        reconciled["_merge"] == "right_only",
        "reconciliation_result"
    ] = "Missing from original privileged listing"

    reconciled.loc[
        reconciled["_merge"] == "left_only",
        "reconciliation_result"
    ] = "Missing from reference listing"

    # Compare usernames without case sensitivity.
    username_matches = (
        reconciled["original_username"].str.casefold()
        == reconciled["reference_username"].str.casefold()
    ).fillna(False)

    username_mismatch = (
        (reconciled["_merge"] == "both")
        & ~username_matches
    )

    reconciled.loc[
        username_mismatch,
        "reconciliation_result"
    ] = "Username mismatch"

    reconciled["as_of_date"] = as_of.isoformat()

    discrepancies = reconciled[
        reconciled["reconciliation_result"] != "Matched"
    ].copy()

    matched_count = (
        reconciled["reconciliation_result"] == "Matched"
    ).sum()

    coverage = matched_count / len(reference) * 100

    summary = {
        "original_accounts": len(original),
        "reference_accounts": len(reference),
        "matched_accounts": int(matched_count),
        "discrepancies": len(discrepancies),
        "coverage_percentage": coverage,
        "validation_status": (
            "REVIEW REQUIRED"
            if not discrepancies.empty
            else "NO DISCREPANCIES IDENTIFIED"
        )
    }

    reconciled = reconciled.drop(columns="_merge")
    discrepancies = discrepancies.drop(columns="_merge")

    return reconciled, discrepancies, summary


def generate_reports(reconciled, discrepancies):
    """Export population reconciliation and discrepancy reports."""

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    results_path = (
        REPORTS_DIR / "privileged_population_results.csv"
    )

    discrepancies_path = (
        REPORTS_DIR / "privileged_population_discrepancies.csv"
    )

    reconciled.to_csv(results_path, index=False)
    discrepancies.to_csv(discrepancies_path, index=False)

    return results_path, discrepancies_path


def main():
    """Execute privileged access evidence validation."""

    parser = argparse.ArgumentParser(
        description="Privileged access population validation"
    )

    parser.add_argument(
        "--as-of",
        required=True,
        type=date.fromisoformat,
        help="Evidence snapshot date (YYYY-MM-DD)"
    )

    args = parser.parse_args()

    user_access, reference = load_evidence()

    reconciled, discrepancies, summary = (
        validate_privileged_population(
            user_access,
            reference,
            args.as_of
        )
    )

    results_path, discrepancies_path = generate_reports(
        reconciled, discrepancies
    )

    print("=" * 85)
    print("AUTOMATED ITGC TESTING TOOL")
    print("Control: Privileged Access Evidence Validation")
    print("=" * 85)

    print(f"System scope: {SYSTEM_SCOPE}")
    print(f"Evidence snapshot date: {args.as_of}")
    print(f"Reference source: {reference['evidence_source'].iloc[0]}")

    print("\nPOPULATION RECONCILIATION SUMMARY")
    print("-" * 85)

    print(f"Original privileged accounts: {summary['original_accounts']}")
    print(f"Reference privileged accounts: {summary['reference_accounts']}")
    print(f"Successfully matched accounts: {summary['matched_accounts']}")
    print(f"Population discrepancies: {summary['discrepancies']}")
    print(f"Reconciliation coverage: {summary['coverage_percentage']:.2f}%")

    print("\nIDENTIFIED DISCREPANCIES")
    print("-" * 85)

    if discrepancies.empty:
        print("No discrepancies identified.")

    else:
        print(
            discrepancies[
                [
                    "account_id",
                    "original_username",
                    "reference_username",
                    "reconciliation_result"
                ]
            ].fillna("-").to_string(index=False)
        )

    print(f"\nValidation status: {summary['validation_status']}")

    if not discrepancies.empty:
        print(
            "Resolve population discrepancies before relying "
            "on privileged access testing results."
        )

    else:
        print(
            "Independent verification of evidence source "
            "and completeness is still required."
        )

    print(f"\nResults report: {results_path.relative_to(BASE_DIR)}")
    print(f"Discrepancy report: {discrepancies_path.relative_to(BASE_DIR)}")
    print("=" * 85)


if __name__ == "__main__":
    main()