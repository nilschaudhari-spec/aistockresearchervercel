"""Deterministic slippage model."""


def apply_slippage(price: float, side: str, slippage_bps: float = 5.0) -> tuple[float, float]:
    """Apply basis-point slippage (unfavorable fill) and return (fill_price, per_unit_slip)."""
    slip = price * (slippage_bps / 10_000.0)
    fill = price + slip if side.upper() == "BUY" else max(0.01, price - slip)
    return round(fill, 4), round(slip, 4)
