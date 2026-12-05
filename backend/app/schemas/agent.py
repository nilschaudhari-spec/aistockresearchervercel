"""AI agent status and workflow execution schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AgentWorkflowOut(BaseModel):
    id: str
    request_text: str
    canonical_symbol: str
    research_type: str
    status: str
    execution_ms: float
    state_snapshot: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}
