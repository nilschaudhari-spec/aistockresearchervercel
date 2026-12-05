"""Money Flow Index (MFI)."""

import numpy as np
import pandas as pd


def calculate_mfi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 14,
) -> pd.Series:
    tp = (high + low + close) / 3.0
    raw_mf = tp * volume
    tp_diff = tp.diff()
    pos_mf = pd.Series(np.where(tp_diff > 0, raw_mf, 0.0), index=close.index)
    neg_mf = pd.Series(np.where(tp_diff < 0, raw_mf, 0.0), index=close.index)
    pos_sum = pos_mf.rolling(window=period, min_periods=period).sum()
    neg_sum = neg_mf.rolling(window=period, min_periods=period).sum()
    mfr = pos_sum / neg_sum.replace(0.0, np.nan)
    mfi = 100.0 - (100.0 / (1.0 + mfr))
    mfi = np.where((neg_sum == 0) & (pos_sum > 0), 100.0, mfi)
    return pd.Series(mfi, index=close.index)
