"""Supervisor agent coordinating validation, conflict detection, and synthesis."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.providers.registry import get_llm_registry


class SupervisorAgent(BaseSpecialistAgent):
    name = "supervisor_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        symbol = context["canonical_symbol"]
        outputs: dict[str, AgentOutput] = context.get("agent_outputs", {})
        contradictions: list[str] = list(context.get("contradictions", []))
        missing: list[str] = list(context.get("missing_data", []))

        # Optional LLM synthesis when an API key is configured
        llm_mode = "deterministic_synthesis_unconfigured_llm"
        llm_narrative = ""
        provider = get_llm_registry().get(context.get("ai_provider"))
        if provider.is_configured():
            try:
                summaries = {k: v.summary for k, v in outputs.items()}
                resp = await provider.generate_structured(
                    "You are a disciplined Indian equity research supervisor. Synthesize only provided verified evidence.",
                    f"Summarize research findings for {symbol}.",
                    {"summaries": summaries, "contradictions": contradictions, "missing": missing},
                )
                llm_narrative = resp.content
                llm_mode = f"live_llm:{resp.provider}"
            except Exception as exc:
                missing.append(f"LLM synthesis unavailable ({exc}); deterministic consolidation used")

        if not llm_narrative:
            lines = [f"[{k}] {v.summary}" for k, v in outputs.items() if v.summary]
            llm_narrative = " ".join(lines)

        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=llm_narrative,
            findings={"synthesis_mode": llm_mode, "agent_count": len(outputs)},
            evidence=[s for o in outputs.values() for s in o.evidence[:2]],
            data_timestamps=[self.now_iso()],
            confidence=round(
                sum(o.confidence for o in outputs.values()) / max(1, len(outputs)), 2
            ),
            limitations=missing,
            contradictions=contradictions,
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
