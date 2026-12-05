"""Bearish Harami candlestick pattern detector."""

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


def detect_bearish_harami(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bullish(prev) and is_bearish(cur)):
        return None
    if not (cur.open <= prev.close and cur.close >= prev.open and body_size(cur) < body_size(prev) * 0.65):
        return None
    trend_ok = prior_trend(bars, idx - 1) == "uptrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.72, 65.0, trend_ok, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close < prev.open
    return PatternMatch(
        pattern_name="Bearish Harami",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.72,
        confirmation_required=f"Close below mother bar open {prev.open:.2f}",
        confirmed=confirmed,
        invalidation_price=round(max(prev.high, cur.high), 4),
        timestamp=cur.timestamp,
        evidence="Small bearish candle contained within prior large bullish body",
    )
