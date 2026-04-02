"""Conversation state manager - tracks multi-turn session state."""
from typing import Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ConversationState:
    """Holds all state for a single conversation session."""
    session_id: str
    stage: str = "GREETING"  # GREETING, IDENTIFY_EMPLOYEE, SHOW_POLICY_CARD, COLLECT_CLAIM_DETAILS, UPLOAD_BILL, SUBMIT_CLAIM, TRACK_CLAIM
    employee_id: Optional[str] = None
    employee_data: Optional[dict] = None
    claim_details: dict = field(default_factory=dict)
    uploaded_bill_text: Optional[str] = None
    application_no: Optional[str] = None
    history: list = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content, "ts": datetime.now().isoformat()})

    def get_history_text(self) -> str:
        return "\n".join([f"{m['role'].upper()}: {m['content']}" for m in self.history[-10:]])


# In-memory session store (per-process)
_sessions: dict[str, ConversationState] = {}


def get_or_create_session(session_id: str) -> ConversationState:
    if session_id not in _sessions:
        _sessions[session_id] = ConversationState(session_id=session_id)
    return _sessions[session_id]


def clear_session(session_id: str):
    if session_id in _sessions:
        del _sessions[session_id]
