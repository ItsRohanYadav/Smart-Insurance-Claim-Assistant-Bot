"""Policy lookup tool - identifies insurance company from policy number and retrieves policy info."""
import re
from backend.cache.in_memory_cache import get_employee, get_all_employees
from backend.config.constants import INSURANCE_COMPANIES, COMPANY_HELPLINES, COMPANY_EMAILS


def identify_company_from_policy(policy_no: str) -> str | None:
    """Identify insurance company from policy number prefix."""
    if not policy_no:
        return None
    prefix = policy_no.strip().upper()[0]
    return INSURANCE_COMPANIES.get(prefix)


def lookup_employee_by_id(employee_id: str) -> dict | None:
    """Look up employee details by employee ID."""
    return get_employee(employee_id.upper())


def lookup_employee_by_policy(policy_no: str) -> dict | None:
    """Find employee by policy number."""
    employees = get_all_employees()
    for emp in employees.values():
        if emp.get("policy_no", "").upper() == policy_no.upper():
            return emp
    return None


def get_policy_summary(employee: dict) -> dict:
    """Build a policy summary card for the given employee."""
    company = employee.get("insurance_company", "Unknown")
    return {
        "employee_name": employee.get("name"),
        "employee_id": employee.get("employee_id"),
        "department": employee.get("department"),
        "designation": employee.get("designation"),
        "insurance_company": company,
        "policy_no": employee.get("policy_no"),
        "sum_insured": f"₹{employee.get('sum_insured', 0):,}",
        "policy_period": f"{employee.get('policy_start')} to {employee.get('policy_end')}",
        "dependents": employee.get("dependents", []),
        "pre_existing": employee.get("pre_existing_conditions", "None"),
        "room_rent_limit": f"₹{employee.get('room_rent_limit', 0):,}/day",
        "helpline": COMPANY_HELPLINES.get(company, "Contact HR"),
        "email": COMPANY_EMAILS.get(company, "hr-insurance@ltm.com"),
    }


def validate_policy_active(employee: dict) -> dict:
    """Check if the employee's policy is currently active."""
    from datetime import date
    today = date.today()
    start = employee.get("policy_start", "")
    end = employee.get("policy_end", "")
    try:
        start_date = date.fromisoformat(start)
        end_date = date.fromisoformat(end)
        active = start_date <= today <= end_date
        days_remaining = (end_date - today).days if active else 0
        return {"active": active, "days_remaining": days_remaining, "policy_end": end}
    except Exception:
        return {"active": False, "days_remaining": 0, "policy_end": end}
