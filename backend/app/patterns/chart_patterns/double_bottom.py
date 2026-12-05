"""Double Bottom chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch
from app.patterns.chart_patterns.base import find_swing_troughs


def detect_double_bottom(bars: Sequence[CandleBar], tolerance_pct: float = 0.02) -> PatternMatch | None:
    if len(bars) < 20:
        return None
    troughs = find_swing_troughs(bars[-60:], window=2)
    if len(troughs) < 2:
        return None
    (i1, t1), (i2, t2) = troughs[-2], troughs[-1]
    if i2 - i1 < 4:
        return None
    if abs(t1 - t2) / max(1e-6, t1) > tolerance_pct:
        return None
    offset = max(0, len(bars) - 60)
    neckline = max(b.high for b in bars[offset + i1 : offset + i2 + 1])
    confirmed = bars[-1].close > neckline
    return PatternMatch(
        pattern_name="Double Bottom",
        category="chart",
        direction="bullish",
        confidence=82.0 if confirmed else 67.0,
        quality_score=79.0,
        reliability_weight=0.90,
        confirmation_required=f"Breakout close above neckline {neckline:.2f}",
        confirmed=confirmed,
        invalidation_price=round(min(t1, t2), 4),
        timestamp=bars[-1].timestamp,
        evidence=f"Twin troughs at {t1:.2f} and {t2:.2f} with neckline {neckline:.2f}",
    )
