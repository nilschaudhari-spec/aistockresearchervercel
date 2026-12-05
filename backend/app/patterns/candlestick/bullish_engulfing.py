"""Bullish Engulfing candlestick pattern detector."""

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


def detect_bullish_engulfing(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bearish(prev) and is_bullish(cur)):
        return None
    if not (cur.open <= prev.close and cur.close >= prev.open and body_size(cur) > body_size(prev)):
        return None
    trend_ok = prior_trend(bars, idx - 1) == "downtrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    ratio = body_size(cur) / max(1e-6, body_size(prev))
    quality, conf = score_pattern(0.95, min(100.0, 65.0 + ratio * 10.0), trend_ok, vol_ratio)
    confirmed = idx + 1 < len(bars) and bars[idx + 1].close > cur.close
    return PatternMatch(
        pattern_name="Bullish Engulfing",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.95,
        confirmation_required=f"Follow-through close above {cur.high:.2f}",
        confirmed=confirmed,
        invalidation_price=round(min(prev.low, cur.low), 4),
        timestamp=cur.timestamp,
        evidence=f"Bullish body ({body_size(cur):.2f}) engulfs prior bearish body ({body_size(prev):.2f})",
    )
