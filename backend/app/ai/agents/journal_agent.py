"""Trade journal specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.research_tools import tool_read_journal


class JournalAgent(BaseSpecialistAgent):
    name = "journal_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        db = context.get("db")
        user_id = context.get("user_id")
        if db is None or not user_id:
            return AgentOutput(agent_name=self.name, status="skipped", summary="No user context", confidence=50.0)
        summary = await tool_read_journal(self.name, db, user_id)
        perf = summary["performance"]
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Journal win rate {perf['win_rate_pct']}% across {perf['total_entries']} logged trades.",
            findings=summary,
            evidence=[summary["behavioral"]["insight"]],
            data_timestamps=[self.now_iso()],
            confidence=80.0,
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
