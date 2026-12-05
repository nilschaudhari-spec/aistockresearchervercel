"""Fundamental analysis API schemas."""

from typing import Any

from pydantic import BaseModel, Field


class FundamentalInputRequest(BaseModel):
    canonical_symbol: str
    period_label: str = "FY26"
    metrics: dict[str, float]
    peers: list[dict[str, Any]] = Field(default_factory=list)


class FundamentalAnalysisOut(BaseModel):
    canonical_symbol: str
    ratios: dict[str, float]
    health: dict[str, Any]
    valuation: dict[str, Any]
    earnings: dict[str, Any]
    peer_comparison: dict[str, Any]
    fundamental_score: float
