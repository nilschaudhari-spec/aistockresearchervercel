"""Double Top chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch
from app.patterns.chart_patterns.base import find_swing_peaks


def detect_double_top(bars: Sequence[CandleBar], tolerance_pct: float = 0.02) -> PatternMatch | None:
    if len(bars) < 20:
        return None
    peaks = find_swing_peaks(bars[-60:], window=2)
    if len(peaks) < 2:
        return None
    (i1, p1), (i2, p2) = peaks[-2], peaks[-1]
    if i2 - i1 < 4:
        return None
    if abs(p1 - p2) / max(1e-6, p1) > tolerance_pct:
        return None
    offset = max(0, len(bars) - 60)
    neckline = min(b.low for b in bars[offset + i1 : offset + i2 + 1])
    last_close = bars[-1].close
    confirmed = last_close < neckline
    return PatternMatch(
        pattern_name="Double Top",
        category="chart",
        direction="bearish",
        confidence=81.0 if confirmed else 66.0,
        quality_score=78.0,
        reliability_weight=0.90,
        confirmation_required=f"Breakdown close below neckline {neckline:.2f}",
        confirmed=confirmed,
        invalidation_price=round(max(p1, p2), 4),
        timestamp=bars[-1].timestamp,
        evidence=f"Twin peaks at {p1:.2f} and {p2:.2f} with neckline {neckline:.2f}",
    )
