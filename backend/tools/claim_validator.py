"""Claim validator - validates claim details against policy rules."""
from datetime import date, datetime
from typing import Tuple


EXCLUDED_CONDITIONS = [
    "cosmetic", "plastic surgery", "dental cleaning", "spectacles",
    "contact lenses", "hearing aid", "fertility", "ivf", "obesity",
    "self-inflicted", "war", "nuclear", "experimental", "alcohol", "drug abuse"
]

REQUIRED_CLAIM_FIELDS = [
    "patient_name", "hospital_name", "admission_date", "discharge_date",
    "diagnosis", "total_bill_amount", "claim_type"
]


def validate_claim_fields(claim_details: dict) -> Tuple[bool, list]:
    """Check all required fields are present and non-empty."""
    missing = [f for f in REQUIRED_CLAIM_FIELDS if not claim_details.get(f)]
    return len(missing) == 0, missing


def check_exclusions(diagnosis: str) -> Tuple[bool, str]:
    """Check if diagnosis falls under excluded conditions."""
    diagnosis_lower = diagnosis.lower()
    for exc in EXCLUDED_CONDITIONS:
        if exc in diagnosis_lower:
            return True, exc
    return False, ""


def check_waiting_period(employee: dict, admission_date_str: str) -> Tuple[bool, str]:
    """Check if the claim is within the initial 30-day waiting period."""
    try:
        policy_start = date.fromisoformat(employee.get("policy_start", ""))
        admission = date.fromisoformat(admission_date_str)
        days_since_start = (admission - policy_start).days
        if days_since_start < 30:
            return False, f"Claim is within initial 30-day waiting period ({days_since_start} days since policy start)"
        return True, ""
    except Exception:
        return True, ""


def validate_dates(admission_date_str: str, discharge_date_str: str) -> Tuple[bool, str]:
    """Validate that admission is before discharge and both are in the past."""
    try:
        admission = date.fromisoformat(admission_date_str)
        discharge = date.fromisoformat(discharge_date_str)
        today = date.today()
        if admission > discharge:
            return False, "Admission date cannot be after discharge date"
        if discharge > today:
            return False, "Discharge date cannot be in the future"
        return True, ""
    except Exception:
        return False, "Invalid date format. Use YYYY-MM-DD"


def full_claim_validation(employee: dict, claim_details: dict) -> dict:
    """Run all validations and return a comprehensive report."""
    issues = []
    warnings = []

    # Field completeness
    fields_ok, missing = validate_claim_fields(claim_details)
    if not fields_ok:
        issues.append(f"Missing required fields: {', '.join(missing)}")

    # Date validation
    dates_ok, date_msg = validate_dates(
        claim_details.get("admission_date", ""),
        claim_details.get("discharge_date", "")
    )
    if not dates_ok:
        issues.append(date_msg)

    # Waiting period
    waiting_ok, waiting_msg = check_waiting_period(employee, claim_details.get("admission_date", ""))
    if not waiting_ok:
        issues.append(waiting_msg)

    # Exclusions
    excluded, exc_match = check_exclusions(claim_details.get("diagnosis", ""))
    if excluded:
        issues.append(f"Diagnosis may fall under excluded condition: '{exc_match}'")

    # Bill amount sanity
    try:
        bill = float(claim_details.get("total_bill_amount", 0))
        sum_insured = employee.get("sum_insured", 0)
        if bill > sum_insured:
            warnings.append(f"Bill amount ₹{bill:,.0f} exceeds sum insured ₹{sum_insured:,}. Only ₹{sum_insured:,} will be covered.")
        if bill <= 0:
            issues.append("Bill amount must be greater than 0")
    except (ValueError, TypeError):
        issues.append("Invalid bill amount")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
    }
