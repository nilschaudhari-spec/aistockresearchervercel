"""Execution simulator enforcing realistic fills and no look-ahead bias."""

from app.backtesting.costs import calculate_indian_transaction_costs
from app.backtesting.slippage import apply_slippage
from app.market_data.base import CandleBar


def simulate_fill(
    bar: CandleBar,
    side: str,
    quantity: int,
    slippage_bps: float = 5.0,
    segment: str = "CASH_DELIVERY",
    override_price: float | None = None,
) -> dict:
    base_price = override_price if override_price is not None else bar.open
    fill_price, per_unit_slip = apply_slippage(base_price, side, slippage_bps)
    turnover = fill_price * quantity
    costs = calculate_indian_transaction_costs(turnover, side, segment=segment)
    return {
        "fill_price": fill_price,
        "slippage_total": round(per_unit_slip * quantity, 2),
        "charges": costs["total_charges"],
        "cost_breakdown": costs,
        "turnover": round(turnover, 2),
    }
