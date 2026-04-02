"""Payout calculator - estimates insurance payout for a claim."""


def calculate_payout(employee: dict, claim_details: dict) -> dict:
    """
    Calculate estimated payout after applying deductions.
    
    Deductions:
    1. Room rent excess (proportionate deduction)
    2. Co-payment (Star Health non-network: 20%)
    3. Non-medical items estimate (5% flat if flagged)
    4. Sum insured cap
    """
    try:
        total_bill = float(claim_details.get("total_bill_amount", 0))
    except (ValueError, TypeError):
        return {"error": "Invalid bill amount"}

    company = employee.get("insurance_company", "")
    room_rent_limit = float(employee.get("room_rent_limit", 5000))
    sum_insured = float(employee.get("sum_insured", 500000))
    deductions = {}
    breakdown = []

    # --- Room Rent Proportionate Deduction ---
    try:
        actual_room_rent = float(claim_details.get("room_rent_per_day", 0))
        admission = claim_details.get("admission_date", "")
        discharge = claim_details.get("discharge_date", "")
        if admission and discharge:
            from datetime import date
            adm = date.fromisoformat(admission)
            dis = date.fromisoformat(discharge)
            days = max((dis - adm).days, 1)
        else:
            days = int(claim_details.get("days_admitted", 1))

        if actual_room_rent > room_rent_limit:
            excess_per_day = actual_room_rent - room_rent_limit
            total_excess = excess_per_day * days
            # Proportionate deduction on total bill
            prop_ratio = excess_per_day / actual_room_rent
            prop_deduction = prop_ratio * total_bill
            deductions["room_rent_excess"] = round(prop_deduction, 2)
            breakdown.append(
                f"Room rent: ₹{actual_room_rent:,.0f}/day (limit ₹{room_rent_limit:,.0f}/day) × {days} days → "
                f"Proportionate deduction ₹{prop_deduction:,.2f}"
            )
    except Exception:
        pass

    # --- Co-payment (Star Health non-network) ---
    claim_type = claim_details.get("claim_type", "cashless").lower()
    if company == "STAR-HEALTH" and claim_type == "reimbursement":
        copay_pct = 0.20
        copay = total_bill * copay_pct
        deductions["co_payment"] = round(copay, 2)
        breakdown.append(f"Star Health non-network co-payment (20%): ₹{copay:,.2f}")

    # --- Non-medical items estimate ---
    if claim_details.get("non_medical_items_present", False):
        non_med = total_bill * 0.05
        deductions["non_medical_items"] = round(non_med, 2)
        breakdown.append(f"Non-medical items (~5% estimate): ₹{non_med:,.2f}")

    total_deductions = sum(deductions.values())
    estimated_payout = max(total_bill - total_deductions, 0)

    # Cap at sum insured
    from backend.memory.long_term_memory import get_claims_by_employee
    prev_claims = get_claims_by_employee(employee.get("employee_id", ""))
    prev_paid = sum(
        float(c.get("estimated_payout", 0))
        for c in prev_claims
        if c.get("status") in ["APPROVED", "PAYMENT_PROCESSED"]
    )
    remaining_cover = max(sum_insured - prev_paid, 0)
    if estimated_payout > remaining_cover:
        cap_deduction = estimated_payout - remaining_cover
        deductions["sum_insured_cap"] = round(cap_deduction, 2)
        estimated_payout = remaining_cover
        breakdown.append(f"Sum insured cap (₹{sum_insured:,} - ₹{prev_paid:,} used = ₹{remaining_cover:,} remaining)")

    return {
        "total_bill": round(total_bill, 2),
        "total_deductions": round(total_deductions, 2),
        "estimated_payout": round(estimated_payout, 2),
        "deduction_breakdown": breakdown,
        "deductions": deductions,
        "remaining_cover_after_claim": round(remaining_cover - estimated_payout, 2),
        "currency": "INR",
    }
