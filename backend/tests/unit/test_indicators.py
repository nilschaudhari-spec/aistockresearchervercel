"""Unit tests for all deterministic technical indicators and edge cases."""

from datetime import datetime, timedelta, timezone

import pandas as pd

from app.indicators.atr import calculate_atr
from app.indicators.bollinger import calculate_bollinger
from app.indicators.ema import calculate_ema
from app.indicators.fibonacci import calculate_fibonacci_levels
from app.indicators.macd import calculate_macd
from app.indicators.pivots import calculate_pivots
from app.indicators.rsi import calculate_rsi
from app.indicators.sma import calculate_sma
from app.market_data.base import CandleBar
from app.services.market_data_service import generate_sample_ohlcv
from app.services.technical_service import analyze_technical_bars


def test_sma_ema_rsi_known_values() -> None:
    s = pd.Series([10.0, 12.0, 14.0, 16.0, 18.0])
    sma3 = calculate_sma(s, 3)
    assert sma3.iloc[-1] == 16.0

    ema3 = calculate_ema(s, 3)
    assert ema3.iloc[-1] > 15.0

    # Strictly rising prices -> RSI = 100
    rising = pd.Series([float(i) for i in range(1, 30)])
    rsi = calculate_rsi(rising, 14)
    assert round(float(rsi.iloc[-1]), 2) == 100.0


def test_edge_cases_short_flat_and_extreme() -> None:
    # Short dataset (< 14 bars)
    short = pd.Series([100.0, 101.0, 102.0])
    assert calculate_rsi(short, 14).isna().all()

    # Flat prices -> RSI = 50, ATR = 0
    flat = pd.Series([100.0] * 30)
    rsi_flat = calculate_rsi(flat, 14)
    assert round(float(rsi_flat.iloc[-1]), 2) == 50.0
    atr_flat = calculate_atr(flat, flat, flat, 14)
    assert float(atr_flat.iloc[-1]) == 0.0

    # Bollinger & MACD sanity
    bb = calculate_bollinger(flat, 20)
    assert float(bb["upper"].iloc[-1]) == 100.0
    assert float(bb["lower"].iloc[-1]) == 100.0
    macd = calculate_macd(flat)
    assert float(macd["macd"].iloc[-1]) == 0.0


def test_pivots_fibonacci_and_full_technical_suite() -> None:
    piv = calculate_pivots(high=110.0, low=90.0, close=100.0)
    assert piv["pivot"] == 100.0
    assert piv["r1"] == 110.0
    assert piv["s1"] == 90.0

    fib = calculate_fibonacci_levels(swing_high=200.0, swing_low=100.0)
    assert fib["retracement_50_0"] == 150.0

    bars = generate_sample_ohlcv("NSE:RELIANCE", days=80)
    res = analyze_technical_bars("NSE:RELIANCE", "1D", bars)
    assert res.indicators.rsi_14 is not None
    assert res.indicators.supertrend is not None
    assert res.indicators.adx_14 is not None
    assert res.indicators.vwap is not None
    assert res.indicators.ichimoku_tenkan is not None
    assert res.indicators.parabolic_sar is not None
    assert 0.0 <= res.technical_score <= 100.0


def test_extreme_spike_does_not_crash() -> None:
    t0 = datetime(2026, 11, 1, tzinfo=timezone.utc)
    bars = [
        CandleBar(
            timestamp=t0 + timedelta(days=i),
            open=100.0 if i < 20 else 100000.0,
            high=105.0 if i < 20 else 120000.0,
            low=95.0 if i < 20 else 90000.0,
            close=102.0 if i < 20 else 110000.0,
            volume=10000.0,
        )
        for i in range(25)
    ]
    res = analyze_technical_bars("NSE:TEST", "1D", bars)
    assert res.last_close == 110000.0
