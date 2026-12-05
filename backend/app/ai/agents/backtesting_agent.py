"""Backtesting specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.backtesting_tools import tool_run_backtest


class BacktestingAgent(BaseSpecialistAgent):
    name = "backtesting_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        if len(bars) < 30:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="Fewer than 30 bars available; historical validation skipped.",
                confidence=30.0,
                limitations=["Insufficient historical bars for backtest"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        res = tool_run_backtest(self.name, bars, context.get("strategy_config"))
        m = res["metrics"]
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Historical validation return {m['total_return_pct']}%, Sharpe {m['sharpe_ratio']}, MaxDD {m['max_drawdown_pct']}% across {m['total_trades']} trades.",
            findings=res,
            evidence=[f"Win rate: {m['win_rate_pct']}%", f"Profit factor: {m['profit_factor']}"],
            data_timestamps=[bars[0].timestamp.isoformat(), bars[-1].timestamp.isoformat()],
            confidence=80.0,
            limitations=res.get("warnings", []),
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
