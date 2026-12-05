"""Permission-guarded backtesting tool for BacktestingAgent."""

from app.backtesting.engine import run_backtest
from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.market_data.base import CandleBar


def tool_run_backtest(
    agent_name: str, bars: list[CandleBar], strategy_config: dict | None = None
) -> dict:
    if not is_agent_tool_allowed(agent_name, "backtest:run"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for backtest:run")
    res = run_backtest(bars, strategy_config)
    return {
        "initial_capital": res["initial_capital"],
        "final_equity": res["final_equity"],
        "metrics": res["metrics"],
        "trade_count": len(res["trades"]),
        "warnings": res["warnings"],
    }
