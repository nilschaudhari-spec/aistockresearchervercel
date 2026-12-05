"""Typed bounded agent workflow state."""

from typing import Any

from pydantic import BaseModel, Field


class ResearchWorkflowState(BaseModel):
    workflow_id: str
    user_id: str
    request: str
    instrument_symbol: str
    instruments: list[str] = Field(default_factory=list)
    timeframe: str = "1D"
    research_type: str = "full_research"
    instrument: dict[str, Any] = Field(default_factory=dict)
    freshness: dict[str, Any] = Field(default_factory=dict)
    market_data_quality: dict[str, Any] = Field(default_factory=dict)
    technical_analysis: dict[str, Any] = Field(default_factory=dict)
    pattern_analysis: dict[str, Any] = Field(default_factory=dict)
    news_analysis: dict[str, Any] = Field(default_factory=dict)
    fundamental_analysis: dict[str, Any] | None = None
    market_regime: dict[str, Any] = Field(default_factory=dict)
    derivatives_analysis: dict[str, Any] = Field(default_factory=dict)
    risk_analysis: dict[str, Any] = Field(default_factory=dict)
    portfolio_analysis: dict[str, Any] | None = None
    backtest_analysis: dict[str, Any] | None = None
    agent_outputs: dict[str, dict[str, Any]] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    missing_data: list[str] = Field(default_factory=list)
    validation_results: dict[str, Any] = Field(default_factory=dict)
    final_report: dict[str, Any] = Field(default_factory=dict)
    status: str = "initialized"
    errors: list[str] = Field(default_factory=list)
    timestamps: dict[str, str] = Field(default_factory=dict)
