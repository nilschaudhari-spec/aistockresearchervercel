"""Support breakdown detector."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.breakout.base import volume_ratio
from app.patterns.candlestick.base import PatternMatch


def detect_support_breakdown(bars: Sequence[CandleBar], lookback: int = 20) -> PatternMatch | None:
    if len(bars) < lookback + 1:
        return None
    prior = bars[-(lookback + 1) : -1]
    cur = bars[-1]
    support = min(b.low for b in prior)
    if cur.close >= support:
        return None
    vr = volume_ratio(bars, lookback)
    conf = min(95.0, 68.0 + (vr - 1.0) * 18.0)
    return PatternMatch(
        pattern_name="Support Breakdown",
        category="breakout",
        direction="bearish",
        confidence=round(max(55.0, conf), 2),
        quality_score=round(min(96.0, 65.0 + vr * 12.0), 2),
        reliability_weight=0.90,
        confirmation_required=f"Stay below {support:.2f} with relative volume >= 1.2x",
        confirmed=vr >= 1.2,
        invalidation_price=round(support * 1.01, 4),
        timestamp=cur.timestamp,
        evidence=f"Close {cur.close:.2f} broke below {lookback}-bar support {support:.2f} (vol {vr:.2f}x)",
    )
