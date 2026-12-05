"""Opening Range Breakout (ORB) detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_opening_range_breakout(
    bars: Sequence[CandleBar], opening_bars: int = 3
) -> PatternMatch | None:
    if len(bars) <= opening_bars:
        return None
    last_day = bars[-1].timestamp.date()
    day_bars = [b for b in bars if b.timestamp.date() == last_day]
    if len(day_bars) <= opening_bars:
        return None
    orb = day_bars[:opening_bars]
    orb_hi = max(b.high for b in orb)
    orb_lo = min(b.low for b in orb)
    cur = day_bars[-1]
    if cur.close > orb_hi:
        return PatternMatch(
            pattern_name="Opening Range Breakout (Bullish)",
            category="breakout",
            direction="bullish",
            confidence=75.0,
            quality_score=74.0,
            reliability_weight=0.82,
            confirmation_required=f"Hold above ORB high {orb_hi:.2f}",
            confirmed=True,
            invalidation_price=round(orb_lo, 4),
            timestamp=cur.timestamp,
            evidence=f"Intraday close {cur.close:.2f} above opening range high {orb_hi:.2f}",
        )
    if cur.close < orb_lo:
        return PatternMatch(
            pattern_name="Opening Range Breakout (Bearish)",
            category="breakout",
            direction="bearish",
            confidence=75.0,
            quality_score=74.0,
            reliability_weight=0.82,
            confirmation_required=f"Stay below ORB low {orb_lo:.2f}",
            confirmed=True,
            invalidation_price=round(orb_hi, 4),
            timestamp=cur.timestamp,
            evidence=f"Intraday close {cur.close:.2f} below opening range low {orb_lo:.2f}",
        )
    return None
