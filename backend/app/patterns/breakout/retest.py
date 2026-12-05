"""Breakout retest detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_breakout_retest(bars: Sequence[CandleBar], lookback: int = 20) -> PatternMatch | None:
    if len(bars) < lookback + 3:
        return None
    zone_bars = bars[-(lookback + 3) : -3]
    level = max(b.high for b in zone_bars)
    breakout_bar, retest_bar, confirm_bar = bars[-3], bars[-2], bars[-1]
    if breakout_bar.close > level and retest_bar.low <= level * 1.005 and confirm_bar.close > level:
        return PatternMatch(
            pattern_name="Breakout Retest (Bullish)",
            category="breakout",
            direction="bullish",
            confidence=82.0,
            quality_score=81.0,
            reliability_weight=0.90,
            confirmation_required=f"Hold above retested level {level:.2f}",
            confirmed=True,
            invalidation_price=round(retest_bar.low, 4),
            timestamp=confirm_bar.timestamp,
            evidence=f"Broke {level:.2f}, successfully retested support, and bounced to {confirm_bar.close:.2f}",
        )
    return None
