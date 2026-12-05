"""Pattern specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.technical_tools import tool_detect_patterns


class PatternAgent(BaseSpecialistAgent):
    name = "pattern_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        symbol = context["canonical_symbol"]
        timeframe = context.get("timeframe", "1D")
        if len(bars) < 5:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="Insufficient bars for candlestick/chart pattern recognition.",
                confidence=0.0,
                limitations=["Fewer than 5 bars available"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        pat = tool_detect_patterns(self.name, symbol, timeframe, bars)
        ev = [
            f"{m['pattern_name']} ({m['direction']}, conf {m['confidence']})"
            for m in (pat["breakouts"] + pat["chart_patterns"] + pat["candlestick_patterns"])[:6]
        ]
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Detected {len(pat['candlestick_patterns'])} candlestick, {len(pat['chart_patterns'])} chart, and {len(pat['breakouts'])} breakout signals (bias: {pat['dominant_bias']}).",
            findings=pat,
            evidence=ev or ["No high-confidence pattern triggered on recent bars"],
            data_timestamps=[bars[-1].timestamp.isoformat()],
            confidence=75.0 if ev else 55.0,
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
