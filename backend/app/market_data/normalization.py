"""Canonical symbol normalization and multi-timeframe OHLCV resampling."""

from datetime import datetime, timezone

import pandas as pd

from app.market_data.base import CandleBar

SUPPORTED_TIMEFRAMES = [
    "1m",
    "3m",
    "5m",
    "10m",
    "15m",
    "30m",
    "45m",
    "1h",
    "2h",
    "4h",
    "1D",
    "1W",
    "1M",
]

_PANDAS_TF_MAP = {
    "1m": "1min",
    "3m": "3min",
    "5m": "5min",
    "10m": "10min",
    "15m": "15min",
    "30m": "30min",
    "45m": "45min",
    "1h": "1h",
    "2h": "2h",
    "4h": "4h",
    "1D": "1D",
    "1W": "1W",
    "1M": "1ME",
}


def normalize_canonical_symbol(symbol: str, default_exchange: str = "NSE") -> str:
    """Normalize symbol to EXCHANGE:SYMBOL format (e.g., RELIANCE -> NSE:RELIANCE)."""
    cleaned = symbol.strip().upper().replace(" ", "")
    if ":" in cleaned:
        exch, sym = cleaned.split(":", 1)
        return f"{exch}:{sym}"
    return f"{default_exchange.upper()}:{cleaned}"


def normalize_candle_series(bars: list[CandleBar]) -> list[CandleBar]:
    """Ensure UTC timezone-aware timestamps and chronological sorting."""
    normalized: list[CandleBar] = []
    for b in bars:
        ts = b.timestamp
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        else:
            ts = ts.astimezone(timezone.utc)
        normalized.append(
            CandleBar(
                timestamp=ts,
                open=float(b.open),
                high=float(b.high),
                low=float(b.low),
                close=float(b.close),
                volume=float(b.volume),
                open_interest=float(b.open_interest) if b.open_interest is not None else None,
                provider=b.provider,
            )
        )
    normalized.sort(key=lambda x: x.timestamp)
    return normalized


def resample_candles(bars: list[CandleBar], target_timeframe: str) -> list[CandleBar]:
    """Deterministically resample OHLCV bars to a higher supported timeframe."""
    if not bars:
        return []
    if target_timeframe not in _PANDAS_TF_MAP:
        raise ValueError(f"Unsupported timeframe: {target_timeframe}")

    df = pd.DataFrame(
        [
            {
                "timestamp": b.timestamp,
                "open": b.open,
                "high": b.high,
                "low": b.low,
                "close": b.close,
                "volume": b.volume,
                "open_interest": b.open_interest if b.open_interest is not None else 0.0,
                "provider": b.provider,
            }
            for b in normalize_candle_series(bars)
        ]
    )
    df = df.set_index("timestamp")
    rule = _PANDAS_TF_MAP[target_timeframe]
    agg = df.resample(rule).agg(
        {
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum",
            "open_interest": "last",
            "provider": "last",
        }
    )
    agg = agg.dropna(subset=["open", "high", "low", "close"])

    result: list[CandleBar] = []
    for ts, row in agg.iterrows():
        dt = ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else datetime.fromisoformat(str(ts))
        result.append(
            CandleBar(
                timestamp=dt,
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                volume=float(row["volume"]),
                open_interest=float(row["open_interest"]) if row["open_interest"] else None,
                provider=str(row["provider"]),
            )
        )
    return result
