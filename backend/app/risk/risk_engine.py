"""Independent deterministic risk engine (decoupled from AI models)."""

from app.risk.liquidity import evaluate_liquidity
from app.risk.position_sizing import atr_position_size, fixed_risk_position_size
from app.risk.risk_limits import RiskLimitsConfig
from app.utils.math_utils import clamp


def evaluate_trade_risk(
    canonical_symbol: str,
    entry_price: float,
    stop_loss: float,
    target_price: float,
    capital: float = 1_000_000.0,
    atr: float | None = None,
    avg_volume: float = 500_000.0,
    lot_size: int = 1,
    limits: RiskLimitsConfig | None = None,
    event_risk_flag: bool = False,
) -> dict:
    cfg = limits or RiskLimitsConfig()
    risk_per_share = abs(entry_price - stop_loss)
    reward_per_share = abs(target_price - entry_price)
    rr = round(reward_per_share / max(1e-6, risk_per_share), 2)

    sizing = fixed_risk_position_size(capital, cfg.max_trade_risk_pct, entry_price, stop_loss, lot_size)
    atr_sizing = (
        atr_position_size(capital, cfg.max_trade_risk_pct, entry_price, atr, lot_size=lot_size)
        if atr and atr > 0
        else None
    )
    liquidity = evaluate_liquidity(avg_volume, entry_price, sizing["position_value"] or 100_000.0)

    violations: list[str] = []
    if rr < cfg.min_risk_reward:
        violations.append(f"Risk-to-reward {rr} is below minimum {cfg.min_risk_reward}")
    if liquidity["avg_daily_turnover_inr"] < cfg.min_daily_turnover_inr:
        violations.append("Insufficient daily liquidity")
    if entry_price > 0 and (risk_per_share / entry_price) * 100.0 > 12.0:
        violations.append("Stop-loss distance exceeds 12% gap/volatility threshold")

    vol_pct = ((atr or risk_per_share) / max(1.0, entry_price)) * 100.0
    risk_score = clamp(
        20.0 + vol_pct * 6.0 + (15.0 if event_risk_flag else 0.0) + (20.0 if violations else 0.0),
        5.0,
        98.0,
    )

    return {
        "canonical_symbol": canonical_symbol,
        "entry_price": round(entry_price, 2),
        "stop_loss": round(stop_loss, 2),
        "target_price": round(target_price, 2),
        "risk_to_reward": rr,
        "position_sizing": sizing,
        "atr_position_sizing": atr_sizing,
        "liquidity": liquidity,
        "event_risk": event_risk_flag,
        "risk_score": round(risk_score, 2),
        "approved": len(violations) == 0,
        "violations": violations,
    }
