"""Base helpers and DataFrame converter for deterministic technical indicators."""

import math
from typing import Sequence

import numpy as np
import pandas as pd

from app.market_data.base import CandleBar


def candles_to_df(bars: Sequence[CandleBar]) -> pd.DataFrame:
    """Convert CandleBar sequence to clean float DataFrame."""
    if not bars:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume"])
    df = pd.DataFrame(
        [
            {
                "timestamp": b.timestamp,
                "open": float(b.open),
                "high": float(b.high),
                "low": float(b.low),
                "close": float(b.close),
                "volume": float(b.volume),
            }
            for b in bars
        ]
    )
    return df


def clean_series(series: pd.Series) -> list[float | None]:
    """Convert pandas Series to JSON-safe float/None list."""
    out: list[float | None] = []
    for val in series.tolist():
        if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
            out.append(None)
        elif pd.isna(val):
            out.append(None)
        else:
            out.append(round(float(val), 4))
    return out


def last_valid(series: pd.Series) -> float | None:
    """Return last non-NaN value from series."""
    valid = series.dropna()
    if valid.empty:
        return None
    val = float(valid.iloc[-1])
    if math.isnan(val) or math.isinf(val):
        return None
    return round(val, 4)


def safe_numpy_divide(num: np.ndarray, den: np.ndarray, fill: float = 0.0) -> np.ndarray:
    return np.where(den == 0, fill, num / np.where(den == 0, 1.0, den))
