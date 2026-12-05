"""Unit tests for candlestick, chart pattern, and breakout detectors."""

from datetime import datetime, timedelta, timezone

from app.market_data.base import CandleBar
from app.patterns.breakout.resistance_breakout import detect_resistance_breakout
from app.patterns.candlestick.bullish_engulfing import detect_bullish_engulfing
from app.patterns.candlestick.hammer import detect_hammer
from app.patterns.candlestick.morning_star import detect_morning_star
from app.patterns.chart_patterns.double_bottom import detect_double_bottom
from app.services.pattern_service import detect_patterns_from_bars


def _dt(i: int) -> datetime:
    return datetime(2026, 10, 1, tzinfo=timezone.utc) + timedelta(days=i)


def test_hammer_and_bullish_engulfing_and_morning_star() -> None:
    # Downtrend followed by Hammer
    bars = [
        CandleBar(timestamp=_dt(i), open=110 - i * 2, high=111 - i * 2, low=108 - i * 2, close=109 - i * 2, volume=1000)
        for i in range(6)
    ]
    hammer = CandleBar(timestamp=_dt(6), open=97.0, high=98.9, low=90.0, close=98.8, volume=2200)
    bars.append(hammer)
    match = detect_hammer(bars, 6)
    assert match is not None
    assert match.direction == "bullish"
    assert match.invalidation_price == 90.0

    # Bullish engulfing after bearish candle
    eng_bars = bars[:6] + [
        CandleBar(timestamp=_dt(6), open=99.0, high=99.5, low=96.0, close=96.5, volume=1000),
        CandleBar(timestamp=_dt(7), open=96.0, high=102.0, low=95.5, close=101.5, volume=2500),
    ]
    eng = detect_bullish_engulfing(eng_bars, 7)
    assert eng is not None
    assert eng.reliability_weight > match.reliability_weight  # Weighted scoring verified

    # Morning Star
    ms_bars = bars[:5] + [
        CandleBar(timestamp=_dt(5), open=102.0, high=102.5, low=96.0, close=96.5, volume=1200),
        CandleBar(timestamp=_dt(6), open=96.0, high=96.5, low=95.0, close=96.1, volume=900),
        CandleBar(timestamp=_dt(7), open=96.5, high=101.5, low=96.2, close=101.0, volume=2400),
    ]
    ms = detect_morning_star(ms_bars, 7)
    assert ms is not None
    assert ms.pattern_name in ("Morning Star", "Morning Doji Star")


def test_resistance_breakout_and_double_bottom() -> None:
    bars = [
        CandleBar(timestamp=_dt(i), open=100.0, high=105.0, low=95.0, close=102.0, volume=1000)
        for i in range(25)
    ]
    bars.append(
        CandleBar(timestamp=_dt(25), open=103.0, high=112.0, low=102.5, close=111.0, volume=2500)
    )
    bo = detect_resistance_breakout(bars, lookback=20)
    assert bo is not None
    assert bo.confirmed is True

    # Double bottom sequence
    prices = [110, 108, 104, 100, 96, 100, 105, 109, 105, 100, 96.2, 101, 106, 111, 113, 115, 116, 117, 118, 119, 120]
    db_bars = [
        CandleBar(timestamp=_dt(i), open=p - 0.5, high=p + 1.0, low=p - 1.0, close=float(p), volume=1500)
        for i, p in enumerate(prices)
    ]
    db_match = detect_double_bottom(db_bars)
    assert db_match is not None
    assert db_match.direction == "bullish"

    full = detect_patterns_from_bars("NSE:TEST", "1D", bars)
    assert full.pattern_score > 50.0
