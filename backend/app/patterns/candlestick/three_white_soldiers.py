"""Three White Soldiers candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    body_size,
    is_bullish,
    prior_trend,
    score_pattern,
    total_range,
)


def detect_three_white_soldiers(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 2:
        return None
    b1, b2, b3 = bars[idx - 2], bars[idx - 1], bars[idx]
    if not (is_bullish(b1) and is_bullish(b2) and is_bullish(b3)):
        return None
    if not (b2.close > b1.close and b3.close > b2.close):
        return None
    if not (b1.open <= b2.open <= b1.close and b2.open <= b3.open <= b2.close):
        return None
    if any(body_size(b) / total_range(b) < 0.55 for b in (b1, b2, b3)):
        return None
    trend_ok = prior_trend(bars, idx - 2) in ("downtrend", "neutral")
    vol_ratio = b3.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.93, 80.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name="Three White Soldiers",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.93,
        confirmation_required=f"Hold above {b2.open:.2f}",
        confirmed=True,
        invalidation_price=round(b1.low, 4),
        timestamp=b3.timestamp,
        evidence="Three consecutive strong bullish closes opening within prior bodies",
    )
