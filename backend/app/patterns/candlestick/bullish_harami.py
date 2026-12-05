"""Bullish Harami candlestick pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    is_bearish,
    is_bullish,
    prior_trend,
    score_pattern,
)


def detect_bullish_harami(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bearish(prev) and is_bullish(cur)):
        return None
    if not (cur.open >= prev.close and cur.close <= prev.open and body_size(cur) < body_size(prev) * 0.65):
        return None
    trend_ok = prior_trend(bars, idx - 1) == "downtrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.72, 65.0, trend_ok, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close > prev.open
    return PatternMatch(
        pattern_name="Bullish Harami",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.72,
        confirmation_required=f"Close above mother bar open {prev.open:.2f}",
        confirmed=confirmed,
        invalidation_price=round(min(prev.low, cur.low), 4),
        timestamp=cur.timestamp,
        evidence="Small bullish candle contained within prior large bearish body",
    )
