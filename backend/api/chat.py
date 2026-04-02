"""Chat API endpoint."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from backend.agents.master_agent import process_message

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str
    message: str
    uploaded_bill_text: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    stage: str
    show_policy_card: bool = False
    show_claim_summary: bool = False
    show_claim_tracker: bool = False
    employee_data: Optional[dict] = None
    policy_summary: Optional[dict] = None
    claim_data: Optional[dict] = None
    application_no: Optional[str] = None


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        result = process_message(req.session_id, req.message, req.uploaded_bill_text)
        return ChatResponse(
            response=result.get("response", ""),
            stage=result.get("stage", ""),
            show_policy_card=result.get("show_policy_card", False),
            show_claim_summary=result.get("show_claim_summary", False),
            show_claim_tracker=result.get("show_claim_tracker", False),
            employee_data=result.get("employee_data"),
            policy_summary=result.get("policy_summary"),
            claim_data=result.get("claim_data"),
            application_no=result.get("application_no"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
