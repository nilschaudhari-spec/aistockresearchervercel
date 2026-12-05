"""Dark Cloud Cover candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    is_bearish,
    is_bullish,
    prior_trend,
    score_pattern,
)


def detect_dark_cloud_cover(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bullish(prev) and is_bearish(cur)):
        return None
    mid = (prev.open + prev.close) / 2.0
    if not (cur.open > prev.high and prev.open < cur.close < mid):
        return None
    trend_ok = prior_trend(bars, idx - 1) == "uptrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.84, 72.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name="Dark Cloud Cover",
        category="candlestick",
        direction="bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.84,
        confirmation_required=f"Next close below {cur.low:.2f}",
        confirmed=idx + 1 < len(bars) and bars[idx + 1].close < cur.low,
        invalidation_price=round(cur.high, 4),
        timestamp=cur.timestamp,
        evidence=f"Opened above prior high and closed below midpoint {mid:.2f}",
    )
