"""Research report API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ResearchRunRequest(BaseModel):
    canonical_symbol: str
    request_text: str = Field(default="Conduct comprehensive multi-agent market research")
    timeframe: str = "1D"
    research_type: str | None = None
    include_backtest: bool = True
    ai_provider: str | None = None
    require_human_approval: bool = False


class WorkflowApprovalRequest(BaseModel):
    approved: bool = True
    reviewer_notes: str = ""


class ResearchReportSummaryOut(BaseModel):
    id: str
    canonical_symbol: str
    exchange: str
    timeframe: str
    research_score: float
    risk_score: float
    created_at: datetime

    model_config = {"from_attributes": True}


class ResearchReportDetailOut(BaseModel):
    id: str
    workflow_id: str | None
    canonical_symbol: str
    exchange: str
    timeframe: str
    research_score: float
    risk_score: float
    report_json: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}
