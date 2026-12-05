"""Portfolio specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.portfolio_tools import tool_analyze_portfolio


class PortfolioAgent(BaseSpecialistAgent):
    name = "portfolio_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        db = context.get("db")
        user_id = context.get("user_id")
        if db is None or not user_id:
            return AgentOutput(
                agent_name=self.name,
                status="skipped",
                summary="No portfolio context supplied.",
                confidence=50.0,
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        analysis = await tool_analyze_portfolio(self.name, db, user_id, context.get("portfolio_id"))
        if analysis is None:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="User has no saved portfolios to evaluate exposure against.",
                confidence=40.0,
                limitations=["No user portfolio found"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Portfolio '{analysis['name']}' equity INR {analysis['performance']['total_equity']}, within_limits={analysis['risk']['within_limits']}.",
            findings=analysis,
            evidence=[f"Diversification score: {analysis['allocation']['diversification_score']}"],
            data_timestamps=[self.now_iso()],
            confidence=85.0,
            limitations=analysis["risk"].get("breaches", []),
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
