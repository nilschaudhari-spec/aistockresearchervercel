"""Fundamental analysis specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.fundamental_tools import tool_analyze_fundamentals


class FundamentalAgent(BaseSpecialistAgent):
    name = "fundamental_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        db = context.get("db")
        symbol = context["canonical_symbol"]
        data = await tool_analyze_fundamentals(self.name, db, symbol) if db is not None else None
        if data is None:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary=f"No fundamental financial statement dataset stored for {symbol}.",
                confidence=25.0,
                limitations=["Fundamental financial statements unavailable in local store"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        ratios = data.get("ratios", {})
        ev = [
            f"ROE: {ratios.get('roe_pct')}%, ROCE: {ratios.get('roce_pct')}%",
            f"P/E: {ratios.get('pe_ratio')}, Debt/Equity: {ratios.get('debt_to_equity')}",
            f"Financial Health Grade: {data['health']['grade']} ({data['health']['health_score']})",
        ]
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Fundamental score {data['fundamental_score']}/100 ({data['valuation']['valuation_status']}, health {data['health']['grade']}).",
            findings=data,
            evidence=ev,
            data_timestamps=[self.now_iso()],
            confidence=84.0,
            limitations=data["health"].get("risk_flags", []),
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
