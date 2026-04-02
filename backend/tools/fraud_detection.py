"""Fraud detection tool - scores claims for fraud risk."""
from datetime import date
from backend.memory.long_term_memory import get_claims_by_employee


FRAUD_KEYWORDS = [
    "cosmetic", "aesthetic", "beauty", "weight loss", "slimming",
    "dental cleaning", "self-harm", "experimental", "unproven"
]


def compute_fraud_score(employee: dict, claim_details: dict) -> dict:
    """
    Compute a fraud risk score (0-100) for a claim.
    
    Score bands:
      0-30  LOW RISK  - normal processing
      31-60 MEDIUM    - enhanced scrutiny
      61-100 HIGH     - field verification + management review
    """
    score = 0
    flags = []

    # 1. Claim within initial waiting period
    try:
        policy_start = date.fromisoformat(employee.get("policy_start", ""))
        admission = date.fromisoformat(claim_details.get("admission_date", ""))
        if (admission - policy_start).days < 30:
            score += 30
            flags.append("Claim within 30-day initial waiting period")
    except Exception:
        pass

    # 2. Bill amount exactly at or near policy limit
    try:
        bill = float(claim_details.get("total_bill_amount", 0))
        sum_insured = float(employee.get("sum_insured", 1))
        ratio = bill / sum_insured
        if 0.95 <= ratio <= 1.0:
            score += 25
            flags.append("Bill amount suspiciously close to sum insured limit")
        elif ratio > 1.0:
            score += 15
            flags.append("Bill exceeds sum insured")
    except Exception:
        pass

    # 3. Fraud keywords in diagnosis
    diagnosis = claim_details.get("diagnosis", "").lower()
    for kw in FRAUD_KEYWORDS:
        if kw in diagnosis:
            score += 20
            flags.append(f"Suspicious keyword in diagnosis: '{kw}'")
            break

    # 4. Multiple recent claims by same employee
    try:
        prev_claims = get_claims_by_employee(employee.get("employee_id", ""))
        recent = [c for c in prev_claims if c.get("status") not in ["REJECTED"]]
        if len(recent) >= 3:
            score += 15
            flags.append(f"Employee has {len(recent)} prior claims")
        elif len(recent) >= 5:
            score += 25
            flags.append(f"High frequency: {len(recent)} prior claims")
    except Exception:
        pass

    # 5. Very short hospitalization with high bill
    try:
        adm = date.fromisoformat(claim_details.get("admission_date", ""))
        dis = date.fromisoformat(claim_details.get("discharge_date", ""))
        days = (dis - adm).days
        bill = float(claim_details.get("total_bill_amount", 0))
        if days == 0 and bill > 50000:
            score += 15
            flags.append("Day stay with unusually high bill")
    except Exception:
        pass

    score = min(score, 100)

    if score <= 30:
        risk_level = "LOW"
        action = "Normal processing"
    elif score <= 60:
        risk_level = "MEDIUM"
        action = "Enhanced document scrutiny required"
    else:
        risk_level = "HIGH"
        action = "Field verification + Management review required"

    return {
        "fraud_score": score,
        "risk_level": risk_level,
        "flags": flags,
        "recommended_action": action,
    }
