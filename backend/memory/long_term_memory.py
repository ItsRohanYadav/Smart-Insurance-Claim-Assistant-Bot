"""Long-term persistent memory using JSON file store.

This module provides permanent storage for claim applications so that
application numbers are NEVER forgotten across sessions.
"""
import json
import os
from datetime import datetime
from backend.config.settings import CLAIMS_DB_PATH


def load_claims_db() -> dict:
    """Load the claims database from disk."""
    if not os.path.exists(CLAIMS_DB_PATH):
        return {"claims": {}}
    with open(CLAIMS_DB_PATH, "r") as f:
        return json.load(f)


def save_claims_db(data: dict):
    """Save the claims database to disk."""
    os.makedirs(os.path.dirname(CLAIMS_DB_PATH), exist_ok=True)
    with open(CLAIMS_DB_PATH, "w") as f:
        json.dump(data, f, indent=2, default=str)


def store_claim(application_no: str, claim_data: dict):
    """Persist a new claim to long-term memory."""
    db = load_claims_db()
    claim_data["application_no"] = application_no
    claim_data["created_at"] = datetime.now().isoformat()
    claim_data["last_updated"] = datetime.now().isoformat()
    db["claims"][application_no] = claim_data
    save_claims_db(db)


def get_claim_by_application_no(application_no: str) -> dict | None:
    """Retrieve a claim by application number."""
    db = load_claims_db()
    return db["claims"].get(application_no)


def get_claims_by_employee(employee_id: str) -> list:
    """Get all claims for a specific employee."""
    db = load_claims_db()
    return [c for c in db["claims"].values() if c.get("employee_id") == employee_id]


def update_claim_status(application_no: str, status: str, notes: str = ""):
    """Update claim status in long-term memory."""
    db = load_claims_db()
    if application_no in db["claims"]:
        db["claims"][application_no]["status"] = status
        db["claims"][application_no]["last_updated"] = datetime.now().isoformat()
        if notes:
            db["claims"][application_no]["status_notes"] = notes
        save_claims_db(db)
        return True
    return False


def get_all_claims() -> dict:
    """Get all claims from long-term memory."""
    db = load_claims_db()
    return db["claims"]
