"""Deterministic math helpers with safe division and rounding."""

import math


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator == 0 or math.isnan(denominator) or math.isinf(denominator):
        return default
    result = numerator / denominator
    if math.isnan(result) or math.isinf(result):
        return default
    return result


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def pct_change(old: float, new: float) -> float:
    return safe_div((new - old) * 100.0, abs(old), 0.0)
