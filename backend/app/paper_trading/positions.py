"""Paper trading virtual position accounting."""


def apply_position_fill(
    current_qty: int,
    current_avg: float,
    side: str,
    fill_qty: int,
    fill_price: float,
) -> tuple[int, float, float]:
    """Update virtual position quantity/average and return (new_qty, new_avg, realized_pnl)."""
    if side.upper() == "BUY":
        new_qty = current_qty + fill_qty
        new_avg = ((current_qty * current_avg) + (fill_qty * fill_price)) / max(1, new_qty)
        return new_qty, round(new_avg, 4), 0.0

    # SELL
    if fill_qty > current_qty:
        raise ValueError(f"Insufficient paper position ({current_qty}) to sell {fill_qty}")
    realized = (fill_price - current_avg) * fill_qty
    new_qty = current_qty - fill_qty
    new_avg = current_avg if new_qty > 0 else 0.0
    return new_qty, round(new_avg, 4), round(realized, 2)
