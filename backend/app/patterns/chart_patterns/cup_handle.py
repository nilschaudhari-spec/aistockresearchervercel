"""Cup and Handle chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_cup_handle(bars: Sequence[CandleBar], lookback: int = 45) -> PatternMatch | None:
    if len(bars) < lookback:
        return None
    window = bars[-lookback:]
    cup = window[:-8]
    handle = window[-8:]
    left_rim = max(b.high for b in cup[:6])
    right_rim = max(b.high for b in cup[-6:])
    cup_bottom = min(b.low for b in cup[6:-6])
    if abs(left_rim - right_rim) / max(1e-6, left_rim) > 0.03:
        return None
    cup_depth = (left_rim - cup_bottom) / max(1e-6, left_rim)
    if not (0.06 <= cup_depth <= 0.35):
        return None
    handle_low = min(b.low for b in handle)
    if handle_low < cup_bottom + (left_rim - cup_bottom) * 0.5:
        return None
    rim = max(left_rim, right_rim)
    confirmed = handle[-1].close > rim
    return PatternMatch(
        pattern_name="Cup and Handle",
        category="chart",
        direction="bullish",
        confidence=83.0 if confirmed else 68.0,
        quality_score=80.0,
        reliability_weight=0.89,
        confirmation_required=f"Breakout close above rim {rim:.2f}",
        confirmed=confirmed,
        invalidation_price=round(handle_low, 4),
        timestamp=bars[-1].timestamp,
        evidence=f"Rounded cup depth {cup_depth*100:.1f}% with shallow handle above {handle_low:.2f}",
    )
