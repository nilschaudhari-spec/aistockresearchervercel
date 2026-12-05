"""Outside Bar candlestick detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import (
    PatternMatch,
    avg_volume,
    is_bullish,
    score_pattern,
)


def detect_outside_bar(bars: Sequence[CandleBar], idx: int) -> PatternMatch | None:
    if idx < 1:
        return None
    prev, cur = bars[idx - 1], bars[idx]
    if not (cur.high > prev.high and cur.low < prev.low):
        return None
    bull = is_bullish(cur)
    vol_ratio = cur.volume / max(1.0, avg_volume(bars, idx))
    quality, conf = score_pattern(0.82, 72.0, True, vol_ratio)
    return PatternMatch(
        pattern_name="Outside Bar",
        category="candlestick",
        direction="bullish" if bull else "bearish",
        confidence=conf,
        quality_score=quality,
        reliability_weight=0.82,
        confirmation_required=f"Follow-through beyond {cur.high:.2f}" if bull else f"Follow-through below {cur.low:.2f}",
        confirmed=idx + 1 < len(bars) and (
            bars[idx + 1].close > cur.close if bull else bars[idx + 1].close < cur.close
        ),
        invalidation_price=round(cur.low if bull else cur.high, 4),
        timestamp=cur.timestamp,
        evidence=f"Bar expands both high ({cur.high:.2f} > {prev.high:.2f}) and low ({cur.low:.2f} < {prev.low:.2f})",
    )
