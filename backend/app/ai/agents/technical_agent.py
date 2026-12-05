"""Technical specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.technical_tools import tool_analyze_technicals


class TechnicalAgent(BaseSpecialistAgent):
    name = "technical_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        symbol = context["canonical_symbol"]
        timeframe = context.get("timeframe", "1D")
        if not bars:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary=f"No historical OHLCV bars available for {symbol}.",
                confidence=0.0,
                limitations=["Missing OHLCV candle dataset"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        ta = tool_analyze_technicals(self.name, symbol, timeframe, bars)
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"{symbol} technical bias is {ta['trend']} (score {ta['technical_score']}/100, RSI {ta['indicators'].get('rsi_14')}).",
            findings=ta,
            evidence=ta.get("evidence", []),
            data_timestamps=[bars[-1].timestamp.isoformat()],
            confidence=min(92.0, 50.0 + len(bars) * 0.4),
            limitations=[] if len(bars) >= 50 else ["Fewer than 50 bars available for long moving averages"],
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
