"""Insurance companies API endpoints."""
from fastapi import APIRouter, HTTPException
from backend.tools.insurance_companies import get_company_info, get_all_companies

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("/")
async def list_companies():
    return get_all_companies()


@router.get("/{company_name}")
async def get_company(company_name: str):
    info = get_company_info(company_name.upper())
    if not info:
        raise HTTPException(status_code=404, detail=f"Company {company_name} not found")
    return info
