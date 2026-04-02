"""In-memory cache for fast employee and policy lookups."""
from functools import lru_cache
import json
import os
from backend.config.settings import EMPLOYEE_DB_PATH


@lru_cache(maxsize=1)
def get_all_employees() -> dict:
    """Cache all employees in memory (loaded once per process)."""
    with open(EMPLOYEE_DB_PATH, "r") as f:
        data = json.load(f)
    return data.get("employees", {})


def get_employee(employee_id: str) -> dict | None:
    """Get employee by ID from in-memory cache."""
    employees = get_all_employees()
    return employees.get(employee_id.upper())


def invalidate_employee_cache():
    """Clear the employee cache (call after updates)."""
    get_all_employees.cache_clear()
