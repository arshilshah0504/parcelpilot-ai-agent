from typing import Any, Literal
from pydantic import BaseModel, Field

Role = Literal["support_agent", "support_manager", "operations_manager", "admin"]

class UserContext(BaseModel):
    user_id: str
    role: Role
    account_scope: list[str] = Field(default_factory=list)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    user: UserContext

class Source(BaseModel):
    document_name: str
    page_number: int
    authority: str
    applicability: str
    freshness: str
    score: float

class ActionProposal(BaseModel):
    proposal_id: str
    action_type: Literal["create_escalation","update_ticket","create_follow_up_task"]
    entity_id: str
    payload: dict[str, Any]
    reason: str
    requires_confirmation: bool = True

class ChatResponse(BaseModel):
    answer: str
    confidence: Literal["High","Medium","Low"]
    sources: list[Source] = []
    tool_activity: list[str] = []
    action_proposal: ActionProposal | None = None

class PrepareActionRequest(BaseModel):
    user: UserContext
    action_type: Literal["create_escalation","update_ticket","create_follow_up_task"]
    entity_id: str
    payload: dict[str, Any]
    reason: str

class ExecuteActionRequest(BaseModel):
    user: UserContext
    proposal_id: str
    confirm: bool
