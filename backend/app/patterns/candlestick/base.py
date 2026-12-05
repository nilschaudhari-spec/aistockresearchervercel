"""Candlestick pattern base schema, geometry helpers, and reliability weighting."""

from datetime import datetime
from typing import Literal, Sequence

from pydantic import BaseModel, Field

from app.market_data.base import CandleBar


class PatternMatch(BaseModel):
    pattern_name: str
    category: Literal["candlestick", "chart", "breakout"]
    direction: Literal["bullish", "bearish", "neutral"]
    confidence: float = Field(ge=0.0, le=100.0)
    quality_score: float = Field(ge=0.0, le=100.0)
    reliability_weight: float = Field(default=1.0, ge=0.1, le=1.5)
    confirmation_required: str
    confirmed: bool = False
    invalidation_price: float | None = None
    timestamp: datetime
    evidence: str


def body_size(bar: CandleBar) -> float:
    return abs(bar.close - bar.open)


def total_range(bar: CandleBar) -> float:
    return max(1e-9, bar.high - bar.low)


def upper_wick(bar: CandleBar) -> float:
    return max(0.0, bar.high - max(bar.open, bar.close))


def lower_wick(bar: CandleBar) -> float:
    return max(0.0, min(bar.open, bar.close) - bar.low)


def is_bullish(bar: CandleBar) -> bool:
    return bar.close > bar.open


def is_bearish(bar: CandleBar) -> bool:
    return bar.close < bar.open


def prior_trend(bars: Sequence[CandleBar], idx: int, lookback: int = 5) -> str:
    """Assess prior short-term trend before index idx."""
    start = max(0, idx - lookback)
    if idx <= start:
        return "neutral"
    ref = bars[start].close
    cur = bars[idx - 1].close
    if cur > ref * 1.01:
        return "uptrend"
    if cur < ref * 0.99:
        return "downtrend"
    return "neutral"


def avg_volume(bars: Sequence[CandleBar], idx: int, lookback: int = 10) -> float:
    start = max(0, idx - lookback)
    slice_vols = [b.volume for b in bars[start:idx]]
    return sum(slice_vols) / len(slice_vols) if slice_vols else bars[idx].volume


def score_pattern(
    base_reliability: float,
    geometry_strength: float,
    trend_aligned: bool,
    volume_ratio: float,
) -> tuple[float, float]:
    """Compute distinct quality_score and calibrated confidence (0-100)."""
    vol_bonus = min(15.0, max(0.0, (volume_ratio - 1.0) * 15.0))
    trend_bonus = 15.0 if trend_aligned else -10.0
    quality = max(10.0, min(100.0, geometry_strength * 0.7 + vol_bonus + (15.0 if trend_aligned else 0.0)))
    confidence = max(10.0, min(98.0, (quality * base_reliability) + trend_bonus * 0.4))
    return round(quality, 2), round(confidence, 2)
