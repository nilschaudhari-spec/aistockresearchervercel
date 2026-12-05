"""Permission-guarded deterministic risk evaluation tool for RiskAgent."""

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.risk.risk_engine import evaluate_trade_risk


def tool_evaluate_risk(
    agent_name: str,
    canonical_symbol: str,
    entry_price: float,
    stop_loss: float,
    target_price: float,
    atr: float | None = None,
    avg_volume: float = 500_000.0,
    lot_size: int = 1,
    event_risk_flag: bool = False,
) -> dict:
    if not is_agent_tool_allowed(agent_name, "risk:calculate"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for risk:calculate")
    return evaluate_trade_risk(
        canonical_symbol=canonical_symbol,
        entry_price=entry_price,
        stop_loss=stop_loss,
        target_price=target_price,
        atr=atr,
        avg_volume=avg_volume,
        lot_size=lot_size,
        event_risk_flag=event_risk_flag,
    )
