"""Unit tests for OHLCV validation, normalization, resampling, and unconfigured provider reporting."""

from datetime import datetime, timedelta, timezone

import pytest

from app.core.exceptions import LiveTradingDisabledError, ProviderNotConfiguredError
from app.market_data.base import CandleBar
from app.market_data.normalization import normalize_canonical_symbol, resample_candles
from app.market_data.providers import BrokerProviderAdapter, LicensedIndianMarketProvider
from app.market_data.validation import detect_provider_mismatch, validate_candles


def test_canonical_symbol_normalization() -> None:
    assert normalize_canonical_symbol("reliance") == "NSE:RELIANCE"
    assert normalize_canonical_symbol("mcx:gold") == "MCX:GOLD"
    assert normalize_canonical_symbol("500325", "BSE") == "BSE:500325"


def test_ohlc_validation_catches_invalid_and_duplicate_bars() -> None:
    t0 = datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc)
    bars = [
        CandleBar(timestamp=t0, open=100, high=105, low=99, close=104, volume=1000),
        CandleBar(timestamp=t0, open=104, high=102, low=101, close=105, volume=-5),
    ]
    report = validate_candles(bars, stale_after_minutes=10, reference_time=t0 + timedelta(hours=2))
    codes = {i.code for i in report.issues}
    assert report.valid is False
    assert "duplicate_timestamp" in codes
    assert "invalid_ohlc" in codes
    assert "negative_volume" in codes
    assert "stale_data" in codes


def test_resampling_and_provider_mismatch() -> None:
    t0 = datetime(2026, 11, 1, 9, 15, tzinfo=timezone.utc)
    bars = [
        CandleBar(timestamp=t0 + timedelta(minutes=i * 5), open=100 + i, high=102 + i, low=99 + i, close=101 + i, volume=500)
        for i in range(3)
    ]
    hourly = resample_candles(bars, "1h")
    assert len(hourly) == 1
    assert hourly[0].open == 100.0
    assert hourly[0].high == 104.0
    assert hourly[0].low == 99.0
    assert hourly[0].close == 103.0
    assert hourly[0].volume == 1500.0

    b_shifted = [bars[0].model_copy(update={"close": 110.0})]
    mismatches = detect_provider_mismatch(bars[:1], b_shifted, tolerance_pct=1.0)
    assert len(mismatches) == 1


@pytest.mark.asyncio
async def test_unconfigured_providers_and_live_trading_guard() -> None:
    licensed = LicensedIndianMarketProvider()
    health = await licensed.health_check()
    assert health.configured is False
    assert health.status == "unconfigured"
    with pytest.raises(ProviderNotConfiguredError):
        await licensed.get_quote("NSE:RELIANCE")

    broker = BrokerProviderAdapter("zerodha")
    with pytest.raises(LiveTradingDisabledError):
        await broker.place_live_order()
