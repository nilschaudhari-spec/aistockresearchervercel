"""Paper trading virtual execution simulator (strictly isolated from live brokers)."""

from app.backtesting.costs import calculate_indian_transaction_costs
from app.backtesting.slippage import apply_slippage


def simulate_paper_fill(
    price: float,
    side: str,
    quantity: int,
    segment: str = "CASH_DELIVERY",
    slippage_bps: float = 3.0,
) -> dict:
    fill_price, per_unit_slip = apply_slippage(price, side, slippage_bps)
    turnover = fill_price * quantity
    costs = calculate_indian_transaction_costs(turnover, side, segment=segment)
    return {
        "fill_price": fill_price,
        "slippage_cost": round(per_unit_slip * quantity, 2),
        "charges": costs["total_charges"],
        "turnover": round(turnover, 2),
    }
