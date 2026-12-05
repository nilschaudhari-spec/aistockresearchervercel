"""Rectangle consolidation chart pattern detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_rectangle(bars: Sequence[CandleBar], lookback: int = 20, max_band_pct: float = 0.05) -> PatternMatch | None:
    if len(bars) < lookback:
        return None
    window = bars[-lookback:]
    hi = max(b.high for b in window[:-1])
    lo = min(b.low for b in window[:-1])
    band = (hi - lo) / max(1e-6, lo)
    if band > max_band_pct:
        return None
    cur = window[-1]
    direction = "bullish" if cur.close > hi else ("bearish" if cur.close < lo else "neutral")
    return PatternMatch(
        pattern_name="Rectangle Range",
        category="chart",
        direction=direction,
        confidence=74.0 if direction != "neutral" else 60.0,
        quality_score=70.0,
        reliability_weight=0.77,
        confirmation_required=f"Close outside [{lo:.2f}, {hi:.2f}]",
        confirmed=direction != "neutral",
        invalidation_price=round(lo if direction == "bullish" else hi, 4),
        timestamp=cur.timestamp,
        evidence=f"Tight horizontal range ({band*100:.2f}%) between {lo:.2f} and {hi:.2f}",
    )
