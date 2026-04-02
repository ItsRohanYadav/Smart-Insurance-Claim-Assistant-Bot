"""Master Agent - orchestrates the full insurance claim conversation flow."""
import uuid
import random
from datetime import datetime
from backend.models.llm import get_llm
from backend.memory.conversation_state import get_or_create_session, ConversationState
from backend.memory.long_term_memory import (
    store_claim, get_claim_by_application_no, get_claims_by_employee, update_claim_status
)
from backend.tools.policy_lookup import lookup_employee_by_id, get_policy_summary, validate_policy_active
from backend.tools.claim_validator import full_claim_validation
from backend.tools.fraud_detection import compute_fraud_score
from backend.tools.payout_calculator import calculate_payout
from backend.tools.insurance_companies import get_company_info
from backend.rag.rag_chain import query_rag
from backend.config.constants import CLAIM_AGENTS, LTM_HR_EMAIL, LTM_HR_PHONE
from backend.guardrails import evaluate_user_message


def generate_application_no() -> str:
    """Generate a unique claim application number."""
    ts = datetime.now().strftime("%y%m%d")
    rand = random.randint(1000, 9999)
    return f"LTM-CLM-{ts}-{rand}"


def assign_claim_agent(company: str) -> dict:
    """Assign a claim processing agent based on insurance company."""
    specific = [a for a in CLAIM_AGENTS if a["specialization"] == company]
    pool = specific if specific else [a for a in CLAIM_AGENTS if a["specialization"] == "ALL"]
    return random.choice(pool) if pool else CLAIM_AGENTS[0]


def process_message(session_id: str, user_message: str, uploaded_bill_text: str = None) -> dict:
    """
    Main entry point: process a user message and return a response.
    Returns: {response, stage, employee_data, claim_data, application_no, show_policy_card, show_claim_summary}
    """
    state = get_or_create_session(session_id)
    state.add_message("user", user_message)
    guardrail = evaluate_user_message(user_message, state.stage)
    if not guardrail.allowed:
        response = guardrail.response or "I can only help with LTM insurance support."
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage}

    msg = user_message.strip().lower()

    # ── STAGE: TRACK CLAIM (special override) ──────────────────────────────
    if state.stage == "TRACK_CLAIM" or any(kw in msg for kw in ["application no", "track claim", "claim status", "my application"]):
        app_no = _extract_app_no(user_message)
        if app_no:
            claim = get_claim_by_application_no(app_no)
            if claim:
                response = _format_claim_status_response(claim)
                state.add_message("assistant", response)
                return {
                    "response": response,
                    "stage": state.stage,
                    "show_claim_tracker": True,
                    "claim_data": claim,
                }
            else:
                response = (f"❌ I couldn't find any claim with application number **{app_no}**.\n\n"
                            f"Please double-check the number and try again, or contact HR at {LTM_HR_EMAIL}.")
                state.add_message("assistant", response)
                return {"response": response, "stage": state.stage}

    # ── STAGE: GREETING ────────────────────────────────────────────────────
    if state.stage == "GREETING":
        state.stage = "IDENTIFY_EMPLOYEE"
        response = (
            "👋 **Welcome to LTM Health Insurance Claim Assistant!**\n\n"
            "I'm your dedicated claims support agent. I can help you:\n"
            "• 📋 **File a new insurance claim**\n"
            "• 🔍 **Check your policy details**\n"
            "• 📊 **Track an existing claim**\n"
            "• ❓ **Answer policy queries**\n\n"
            "To get started, please tell me — **what would you like help with today?**"
        )
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage}

    # ── STAGE: IDENTIFY_EMPLOYEE ───────────────────────────────────────────
    if state.stage == "IDENTIFY_EMPLOYEE":
        if any(kw in msg for kw in ["claim", "file", "insurance", "policy", "raise", "submit"]):
            response = "Sure! I'll need to verify your identity first.\n\n🪪 Please provide your **Employee ID** (e.g., LTM001)."
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage}

        # Try to extract an employee ID
        emp_id = _extract_employee_id(user_message)
        if emp_id:
            employee = lookup_employee_by_id(emp_id)
            if employee:
                state.employee_id = emp_id.upper()
                state.employee_data = employee
                state.stage = "SHOW_POLICY_CARD"
                policy_validity = validate_policy_active(employee)
                summary = get_policy_summary(employee)
                response = _format_policy_card(employee, summary, policy_validity)
                state.add_message("assistant", response)
                return {
                    "response": response,
                    "stage": state.stage,
                    "employee_data": employee,
                    "policy_summary": summary,
                    "show_policy_card": True,
                }
            else:
                response = (f"❌ I couldn't find any employee with ID **{emp_id.upper()}**.\n\n"
                            "Please check and re-enter your Employee ID, or contact HR:\n"
                            f"📧 {LTM_HR_EMAIL} | 📞 {LTM_HR_PHONE}")
                state.add_message("assistant", response)
                return {"response": response, "stage": state.stage}

        # General query — use RAG
        rag_result = query_rag(user_message)
        response = rag_result.get("answer", "I'm here to help! Please share your Employee ID to proceed with a claim.")
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage}

    # ── STAGE: SHOW_POLICY_CARD ────────────────────────────────────────────
    if state.stage == "SHOW_POLICY_CARD":
        if any(kw in msg for kw in ["wrong", "incorrect", "error", "not correct", "report"]):
            response = (
                "I'm sorry about the incorrect details! 😔\n\n"
                "Please reach out to HR to correct your policy information:\n\n"
                f"📧 **Email:** {LTM_HR_EMAIL}\n"
                f"📞 **Phone:** {LTM_HR_PHONE}\n"
                f"👤 **HR Contact:** Ms. Anita Singh (Ext: 2034)\n\n"
                "They will update your records within 2 working days."
            )
            state.stage = "IDENTIFY_EMPLOYEE"
            state.employee_data = None
            state.employee_id = None
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage}

        if any(kw in msg for kw in ["continue", "yes", "proceed", "correct", "ok", "sure", "claim"]):
            state.stage = "COLLECT_CLAIM_DETAILS"
            response = (
                "Great! Let's get your claim started. 📝\n\n"
                "I'll need the following details. Please provide them one by one or all at once:\n\n"
                "1. **Patient Name** (you or dependent)\n"
                "2. **Hospital Name** & City\n"
                "3. **Admission Date** (YYYY-MM-DD)\n"
                "4. **Discharge Date** (YYYY-MM-DD)\n"
                "5. **Diagnosis / Reason for hospitalization**\n"
                "6. **Total Bill Amount** (₹)\n"
                "7. **Claim Type**: Cashless or Reimbursement\n"
                "8. **Room Rent per day** (₹) — if applicable\n\n"
                "You can also **upload the hospital bill PDF** using the 📎 button below."
            )
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage}

        # General policy question
        rag_result = query_rag(user_message)
        response = rag_result.get("answer", "Could you please confirm if the details shown are correct? Type **Continue** to proceed or **Report Wrong Detail** if anything is incorrect.")
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage}

    # ── STAGE: COLLECT_CLAIM_DETAILS ──────────────────────────────────────
    if state.stage == "COLLECT_CLAIM_DETAILS":
        # Extract claim details from message
        _parse_claim_details_from_message(state, user_message)

        # If bill text was uploaded, merge it
        if uploaded_bill_text:
            from backend.tools.document_parser import extract_bill_details_from_text
            extracted = extract_bill_details_from_text(uploaded_bill_text)
            for k, v in extracted.items():
                if k not in state.claim_details or not state.claim_details[k]:
                    state.claim_details[k] = v
            state.uploaded_bill_text = uploaded_bill_text

        # Check completeness
        required = ["patient_name", "hospital_name", "admission_date", "discharge_date", "diagnosis", "total_bill_amount"]
        missing = [f for f in required if not state.claim_details.get(f)]

        if missing:
            field_labels = {
                "patient_name": "Patient Name",
                "hospital_name": "Hospital Name",
                "admission_date": "Admission Date (YYYY-MM-DD)",
                "discharge_date": "Discharge Date (YYYY-MM-DD)",
                "diagnosis": "Diagnosis/Reason for hospitalization",
                "total_bill_amount": "Total Bill Amount (₹)",
            }
            missing_display = "\n".join([f"  • {field_labels.get(f, f)}" for f in missing])
            response = (
                f"Got some details! I still need the following information:\n\n"
                f"{missing_display}\n\n"
                "Please provide the missing details to proceed."
            )
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage, "claim_details": state.claim_details}

        # All details collected — move to review
        state.stage = "REVIEW_AND_SUBMIT"
        response = _format_claim_review(state)
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage, "claim_details": state.claim_details}

    # ── STAGE: REVIEW_AND_SUBMIT ───────────────────────────────────────────
    if state.stage == "REVIEW_AND_SUBMIT":
        if uploaded_bill_text and not state.uploaded_bill_text:
            state.uploaded_bill_text = uploaded_bill_text

        if any(kw in msg for kw in ["submit", "confirm", "yes", "raise", "proceed", "ok", "sure"]):
            return _submit_claim(state)

        if any(kw in msg for kw in ["edit", "change", "wrong", "incorrect", "modify"]):
            state.stage = "COLLECT_CLAIM_DETAILS"
            response = "Sure, let's edit the details. What would you like to change?"
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage}

        response = (
            "Please review the claim details above.\n\n"
            "👉 Type **Submit** to raise the claim request\n"
            "✏️ Type **Edit** to modify any details"
        )
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage}

    # ── STAGE: CLAIM_SUBMITTED ─────────────────────────────────────────────
    if state.stage == "CLAIM_SUBMITTED":
        if any(kw in msg for kw in ["new claim", "another claim", "start over"]):
            state.stage = "COLLECT_CLAIM_DETAILS"
            state.claim_details = {}
            response = "Sure! Let's start a new claim. Please provide the patient name and hospitalization details."
            state.add_message("assistant", response)
            return {"response": response, "stage": state.stage}

        # RAG for post-submission queries
        rag_result = query_rag(user_message)
        response = rag_result.get("answer", f"Your claim **{state.application_no}** has been submitted. Is there anything else I can help with?")
        state.add_message("assistant", response)
        return {"response": response, "stage": state.stage, "application_no": state.application_no}

    # ── FALLBACK: RAG ──────────────────────────────────────────────────────
    rag_result = query_rag(user_message)
    response = rag_result.get("answer", "I'm here to help with your insurance claim. Please provide your Employee ID to get started.")
    state.add_message("assistant", response)
    return {"response": response, "stage": state.stage}


# ── HELPERS ────────────────────────────────────────────────────────────────

def _extract_employee_id(text: str) -> str | None:
    import re
    m = re.search(r"\b(LTM\d{3,6})\b", text, re.IGNORECASE)
    return m.group(1) if m else None


def _extract_app_no(text: str) -> str | None:
    import re
    m = re.search(r"(LTM-CLM-\d{6}-\d{4})", text, re.IGNORECASE)
    return m.group(1) if m else None


def _parse_claim_details_from_message(state: ConversationState, text: str):
    """Simple key-value extraction from free text."""
    import re
    cd = state.claim_details

    patterns = {
        "patient_name": r"patient[:\s]+([A-Za-z\s]+?)(?:\n|,|hospital|admission|$)",
        "hospital_name": r"hospital[:\s]+([A-Za-z\s,\.]+?)(?:\n|,|admission|city|$)",
        "admission_date": r"admission[:\s]+(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{4})",
        "discharge_date": r"discharge[:\s]+(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{4})",
        "diagnosis": r"diagnosis[:\s]+([A-Za-z0-9\s,\-]+?)(?:\n|bill|amount|$)",
        "total_bill_amount": r"(?:bill|amount|total)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{2})?)",
        "claim_type": r"(cashless|reimbursement)",
        "room_rent_per_day": r"room rent[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{2})?)",
        "days_admitted": r"(\d+)\s*days?",
    }

    for field, pattern in patterns.items():
        if not cd.get(field):
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                cd[field] = m.group(1).strip().replace(",", "")

    # Clean up amount fields
    for amt_field in ["total_bill_amount", "room_rent_per_day"]:
        if cd.get(amt_field):
            cd[amt_field] = re.sub(r"[^0-9.]", "", str(cd[amt_field]))


def _format_policy_card(employee: dict, summary: dict, validity: dict) -> str:
    active_status = "✅ **ACTIVE**" if validity.get("active") else "❌ **EXPIRED**"

    # ✅ FIX: avoid any inline escape or nested f-string
    days_remaining_text = ""
    if validity.get("active"):
        days = validity.get("days_remaining")
        days_remaining_text = f" ({days} days remaining)"

    return (
        f"✅ Employee verified! Here are your insurance details:\n\n"
        f"---\n"
        f"👤 **Name:** {employee.get('name')}\n"
        f"🏢 **Department:** {employee.get('department')} — {employee.get('designation')}\n"
        f"🏥 **Insurance Company:** {employee.get('insurance_company')}\n"
        f"📋 **Policy No:** `{employee.get('policy_no')}`\n"
        f"💰 **Sum Insured:** {summary.get('sum_insured')}\n"
        f"📅 **Policy Period:** {summary.get('policy_period')}\n"
        f"👨‍👩‍👧 **Dependents:** {', '.join(employee.get('dependents', ['None']))}\n"
        f"🏨 **Room Rent Limit:** {summary.get('room_rent_limit')}\n"
        f"⚕️ **Pre-existing Conditions:** {summary.get('pre_existing')}\n"
        f"📊 **Policy Status:** {active_status}{days_remaining_text}\n\n"
        f"---\n\n"
        f"Are these details correct?\n"
        f"👉 Type **Continue** to proceed with your claim\n"
        f"⚠️ Type **Report Wrong Detail** to contact HR for corrections"
    )

def _format_claim_review(state: ConversationState) -> str:
    cd = state.claim_details
    emp = state.employee_data
    validation = full_claim_validation(emp, cd)
    fraud = compute_fraud_score(emp, cd)
    payout = calculate_payout(emp, cd)

    review = (
        f"📋 **Claim Review Summary**\n\n"
        f"**Patient:** {cd.get('patient_name', 'N/A')}\n"
        f"**Hospital:** {cd.get('hospital_name', 'N/A')}\n"
        f"**Admission:** {cd.get('admission_date', 'N/A')}\n"
        f"**Discharge:** {cd.get('discharge_date', 'N/A')}\n"
        f"**Diagnosis:** {cd.get('diagnosis', 'N/A')}\n"
        f"**Total Bill:** ₹{float(cd.get('total_bill_amount', 0)):,.2f}\n"
        f"**Claim Type:** {cd.get('claim_type', 'Reimbursement').title()}\n\n"
    )

    if payout.get("estimated_payout") is not None:
        review += (
            f"💰 **Estimated Payout: ₹{payout.get('estimated_payout', 0):,.2f}**\n"
            f"  Total Deductions: ₹{payout.get('total_deductions', 0):,.2f}\n\n"
        )

    if not validation.get("valid"):
        review += f"⚠️ **Validation Issues:**\n"
        for issue in validation.get("issues", []):
            review += f"  • {issue}\n"
        review += "\n"

    if validation.get("warnings"):
        for warn in validation.get("warnings", []):
            review += f"ℹ️ {warn}\n"
        review += "\n"

    risk = fraud.get("risk_level", "LOW")
    review += f"🔍 **Risk Assessment:** {risk} RISK\n\n"

    review += "---\n\nType **Submit** to raise the claim request or **Edit** to modify details."
    return review


def _submit_claim(state: ConversationState) -> dict:
    """Finalize and persist the claim."""
    emp = state.employee_data
    cd = state.claim_details
    app_no = generate_application_no()
    agent = assign_claim_agent(emp.get("insurance_company", "ALL"))
    payout = calculate_payout(emp, cd)
    fraud = compute_fraud_score(emp, cd)

    claim_record = {
        "application_no": app_no,
        "employee_id": emp.get("employee_id"),
        "employee_name": emp.get("name"),
        "insurance_company": emp.get("insurance_company"),
        "policy_no": emp.get("policy_no"),
        "status": "UNDER_REVIEW",
        "claim_details": cd,
        "estimated_payout": payout.get("estimated_payout", 0),
        "payout_breakdown": payout,
        "fraud_score": fraud.get("fraud_score", 0),
        "risk_level": fraud.get("risk_level", "LOW"),
        "assigned_agent": agent,
        "submitted_at": datetime.now().isoformat(),
        "bill_uploaded": state.uploaded_bill_text is not None,
    }

    store_claim(app_no, claim_record)
    state.application_no = app_no
    state.stage = "CLAIM_SUBMITTED"

    response = (
        f"🎉 **Claim Successfully Submitted!**\n\n"
        f"---\n"
        f"📌 **Application No:** `{app_no}`\n"
        f"👤 **Claimant:** {emp.get('name')}\n"
        f"🏥 **Insurance:** {emp.get('insurance_company')}\n"
        f"💰 **Estimated Payout:** ₹{payout.get('estimated_payout', 0):,.2f}\n"
        f"📊 **Status:** UNDER REVIEW\n"
        f"👨‍💼 **Assigned Agent:** {agent.get('name')} ({agent.get('id')})\n\n"
        f"---\n\n"
        f"✅ **What happens next?**\n"
        f"1. Your claim has been assigned to {agent.get('name')}\n"
        f"2. You will receive an email at {emp.get('email')} within 24 hours\n"
        f"3. Processing time: 7–30 working days depending on insurer\n"
        f"4. Track your claim using Application No: **{app_no}**\n\n"
        f"📞 **Insurer Helpline:** {emp.get('insurance_company')} — contact via the company panel\n"
        f"📧 **HR Support:** {LTM_HR_EMAIL}"
    )
    state.add_message("assistant", response)
    return {
        "response": response,
        "stage": state.stage,
        "application_no": app_no,
        "show_claim_summary": True,
        "claim_data": claim_record,
    }


def _format_claim_status_response(claim: dict) -> str:
    cd = claim.get("claim_details", {})
    agent = claim.get("assigned_agent", {})
    return (
        f"📊 **Claim Status Report**\n\n"
        f"📌 **Application No:** `{claim.get('application_no')}`\n"
        f"👤 **Employee:** {claim.get('employee_name')}\n"
        f"🏥 **Insurer:** {claim.get('insurance_company')}\n"
        f"📋 **Policy No:** {claim.get('policy_no')}\n\n"
        f"**Claim Details:**\n"
        f"  • Patient: {cd.get('patient_name', 'N/A')}\n"
        f"  • Hospital: {cd.get('hospital_name', 'N/A')}\n"
        f"  • Diagnosis: {cd.get('diagnosis', 'N/A')}\n"
        f"  • Admission: {cd.get('admission_date', 'N/A')}\n"
        f"  • Discharge: {cd.get('discharge_date', 'N/A')}\n"
        f"  • Total Bill: ₹{float(cd.get('total_bill_amount', 0)):,.2f}\n\n"
        f"💰 **Estimated Payout:** ₹{float(claim.get('estimated_payout', 0)):,.2f}\n"
        f"📊 **Current Status:** **{claim.get('status', 'UNDER_REVIEW')}**\n"
        f"👨‍💼 **Assigned Agent:** {agent.get('name', 'N/A')} ({agent.get('id', 'N/A')})\n"
        f"📅 **Submitted On:** {claim.get('submitted_at', 'N/A')[:10]}\n"
        f"🔄 **Last Updated:** {claim.get('last_updated', 'N/A')[:10]}"
    )
