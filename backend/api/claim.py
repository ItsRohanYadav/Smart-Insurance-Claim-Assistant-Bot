"""Claim management API endpoints."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from backend.memory.long_term_memory import (
    get_claim_by_application_no, get_claims_by_employee,
    update_claim_status, get_all_claims
)

router = APIRouter(prefix="/claim", tags=["claim"])


class StatusUpdateRequest(BaseModel):
    application_no: str
    status: str
    notes: Optional[str] = ""


@router.get("/track/{application_no}")
async def track_claim(application_no: str):
    claim = get_claim_by_application_no(application_no)
    if not claim:
        raise HTTPException(status_code=404, detail=f"Claim {application_no} not found")
    return claim


@router.get("/employee/{employee_id}")
async def get_employee_claims(employee_id: str):
    claims = get_claims_by_employee(employee_id.upper())
    return {"employee_id": employee_id, "total_claims": len(claims), "claims": claims}


@router.post("/status/update")
async def update_status(req: StatusUpdateRequest):
    ok = update_claim_status(req.application_no, req.status, req.notes)
    if not ok:
        raise HTTPException(status_code=404, detail="Claim not found")
    return {"success": True, "application_no": req.application_no, "new_status": req.status}


@router.get("/all")
async def list_all_claims():
    return get_all_claims()
