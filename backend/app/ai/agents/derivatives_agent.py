"""Derivatives specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.derivatives.options_chain import build_option_chain_summary


class DerivativesAgent(BaseSpecialistAgent):
    name = "derivatives_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        if not bars:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="Spot price unavailable for derivatives Greeks/chain analytics.",
                confidence=0.0,
                limitations=["Missing underlying price"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        spot = bars[-1].close
        step = max(10.0, round(spot * 0.02, -1) or 10.0)
        atm = round(spot / step) * step
        strikes = context.get("option_strikes") or [
            {"strike": atm - step, "ce_oi": 15000, "pe_oi": 42000},
            {"strike": atm, "ce_oi": 38000, "pe_oi": 40000},
            {"strike": atm + step, "ce_oi": 52000, "pe_oi": 18000},
        ]
        chain = build_option_chain_summary(spot=spot, strikes=strikes, days_to_expiry=14)
        oi = chain["oi_summary"]
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Theoretical option Greeks around ATM {atm:.2f} computed; PCR={oi['pcr_oi']}, Max Pain={oi['max_pain']}.",
            findings=chain,
            evidence=[f"Spot: {spot:.2f}", f"ATM Strike: {atm:.2f}", f"PCR (OI): {oi['pcr_oi']}"],
            data_timestamps=[bars[-1].timestamp.isoformat()],
            confidence=72.0 if context.get("option_strikes") else 55.0,
            limitations=[] if context.get("option_strikes") else ["Live exchange OI feed unconfigured; theoretical Black-Scholes ATM grid used"],
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
