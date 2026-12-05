"""Pattern recognition response schemas."""

from pydantic import BaseModel, Field

from app.patterns.candlestick.base import PatternMatch


class PatternAnalysisResponse(BaseModel):
    canonical_symbol: str
    timeframe: str
    candlestick_patterns: list[PatternMatch] = Field(default_factory=list)
    chart_patterns: list[PatternMatch] = Field(default_factory=list)
    breakouts: list[PatternMatch] = Field(default_factory=list)
    volume_confirmation: dict = Field(default_factory=dict)
    dominant_bias: str = "neutral"
    pattern_score: float = 50.0
