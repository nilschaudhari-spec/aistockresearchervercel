"""Volume spike confirmation helper."""

from typing import Sequence

from app.market_data.base import CandleBar
from app.patterns.breakout.base import volume_ratio


def check_volume_confirmation(bars: Sequence[CandleBar], min_ratio: float = 1.5) -> dict:
    vr = volume_ratio(bars)
    return {
        "relative_volume": round(vr, 2),
        "confirmed": vr >= min_ratio,
        "threshold": min_ratio,
    }
