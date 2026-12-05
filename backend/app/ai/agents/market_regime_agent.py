"""Market regime specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.market_regime.classifier import classify_market_regime


class MarketRegimeAgent(BaseSpecialistAgent):
    name = "market_regime_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        closes = [b.close for b in bars]
        changes = [
            ((bars[i].close - bars[i - 1].close) / bars[i - 1].close * 100.0)
            for i in range(max(1, len(bars) - 10), len(bars))
            if bars[i - 1].close > 0
        ]
        regime = classify_market_regime(closes, changes)
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Market regime classified as '{regime['regime']}' (volatility: {regime['volatility_regime']} at {regime['volatility_pct']}%).",
            findings=regime,
            evidence=[
                f"20-bar trend change: {regime['trend_20d_pct']}%",
                f"Realized volatility: {regime['volatility_pct']}% ({regime['volatility_regime']})",
            ],
            data_timestamps=[bars[-1].timestamp.isoformat()] if bars else [],
            confidence=78.0 if len(bars) >= 20 else 50.0,
            limitations=[] if len(bars) >= 20 else ["Short history for 20-day regime trend"],
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
