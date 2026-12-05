"""Fixed-risk and ATR-based deterministic position sizing."""

import math


def fixed_risk_position_size(
    capital: float,
    risk_pct: float,
    entry_price: float,
    stop_loss: float,
    lot_size: int = 1,
) -> dict:
    risk_amount = capital * (risk_pct / 100.0)
    per_unit_risk = abs(entry_price - stop_loss)
    if per_unit_risk <= 1e-6:
        return {"quantity": 0, "risk_amount": round(risk_amount, 2), "position_value": 0.0, "per_unit_risk": 0.0}
    raw_qty = math.floor(risk_amount / per_unit_risk)
    qty = (raw_qty // max(1, lot_size)) * max(1, lot_size)
    return {
        "quantity": int(max(0, qty)),
        "risk_amount": round(qty * per_unit_risk, 2),
        "position_value": round(qty * entry_price, 2),
        "per_unit_risk": round(per_unit_risk, 4),
    }


def atr_position_size(
    capital: float,
    risk_pct: float,
    entry_price: float,
    atr: float,
    atr_multiplier: float = 2.0,
    lot_size: int = 1,
) -> dict:
    stop_loss = max(0.01, entry_price - atr * atr_multiplier)
    res = fixed_risk_position_size(capital, risk_pct, entry_price, stop_loss, lot_size=lot_size)
    res["atr_stop_loss"] = round(stop_loss, 4)
    return res
