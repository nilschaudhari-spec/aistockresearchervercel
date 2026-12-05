"""Previous bar high/low breakout detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.candlestick.base import PatternMatch


def detect_previous_high_low(bars: Sequence[CandleBar]) -> PatternMatch | None:
    if len(bars) < 2:
        return None
    prev, cur = bars[-2], bars[-1]
    if cur.close > prev.high:
        return PatternMatch(
            pattern_name="Previous High Breakout",
            category="breakout",
            direction="bullish",
            confidence=68.0,
            quality_score=67.0,
            reliability_weight=0.75,
            confirmation_required=f"Stay above {prev.high:.2f}",
            confirmed=True,
            invalidation_price=round(prev.low, 4),
            timestamp=cur.timestamp,
            evidence=f"Close {cur.close:.2f} > prior high {prev.high:.2f}",
        )
    if cur.close < prev.low:
        return PatternMatch(
            pattern_name="Previous Low Breakdown",
            category="breakout",
            direction="bearish",
            confidence=68.0,
            quality_score=67.0,
            reliability_weight=0.75,
            confirmation_required=f"Stay below {prev.low:.2f}",
            confirmed=True,
            invalidation_price=round(prev.high, 4),
            timestamp=cur.timestamp,
            evidence=f"Close {cur.close:.2f} < prior low {prev.low:.2f}",
        )
    return None
