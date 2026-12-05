"""Piercing Pattern candlestick detector."""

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


def detect_piercing(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (is_bearish(prev) and is_bullish(cur)):
        return None
    mid = (prev.open + prev.close) / 2.0
    if not (cur.open < prev.low and mid < cur.close < prev.open):
        return None
    trend_ok = prior_trend(bars, idx - 1) == "downtrend"
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.84, 72.0, trend_ok, vol_ratio)
    return PatternMatch(
        pattern_name="Piercing Pattern",
        category="candlestick",
        direction="bullish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.84,
        confirmation_required=f"Next close above {cur.high:.2f}",
        confirmed=idx + 1 < len(bars) and bars[idx + 1].close > cur.high,
        invalidation_price=round(cur.low, 4),
        timestamp=cur.timestamp,
        evidence=f"Opened below prior low and closed above midpoint {mid:.2f}",
    )
