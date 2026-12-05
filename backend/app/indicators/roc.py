"""Rate of Change (ROC)."""

import numpy as np
import pandas as pd


def calculate_roc(close: pd.Series, period: int = 12) -> pd.Series:
    prev = close.shift(period).replace(0.0, np.nan)
    return ((close - prev) / prev) * 100.0
