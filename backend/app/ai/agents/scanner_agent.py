"""Scanner and Journal specialist agents + Supervisor agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.scanner_tools import tool_run_scanner
from app.schemas.scanner import ScannerRunRequest


class ScannerAgent(BaseSpecialistAgent):
    name = "scanner_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        db = context.get("db")
        if db is None:
            return AgentOutput(agent_name=self.name, status="partial", summary="No DB session", confidence=0.0)
        res = await tool_run_scanner(self.name, db, ScannerRunRequest())
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Scanned market universe and found {res['total']} matching instruments.",
            findings=res,
            evidence=[r["canonical_symbol"] for r in res["results"][:5]],
            data_timestamps=[self.now_iso()],
            confidence=85.0,
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
