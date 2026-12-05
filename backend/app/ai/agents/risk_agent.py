"""Independent Risk Management specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.risk_tools import tool_evaluate_risk


class RiskAgent(BaseSpecialistAgent):
    name = "risk_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        bars = context.get("bars", [])
        symbol = context["canonical_symbol"]
        if not bars:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="Insufficient data for trade risk assessment.",
                confidence=0.0,
                limitations=["No price history available"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        last_close = bars[-1].close
        tech_findings = context.get("technical_findings", {})
        atr = tech_findings.get("indicators", {}).get("atr_14") or (last_close * 0.02)
        supports = tech_findings.get("support_levels", [])
        resistances = tech_findings.get("resistance_levels", [])

        sl = round(min(supports[-1] if supports else last_close - 2 * atr, last_close - 1.5 * atr), 2)
        sl = max(0.01, sl)
        risk_dist = max(0.01, last_close - sl)
        target = round(max(resistances[0] if resistances else last_close + 2 * risk_dist, last_close + 2.0 * risk_dist), 2)
        avg_vol = sum(b.volume for b in bars[-20:]) / max(1, len(bars[-20:]))

        risk_eval = tool_evaluate_risk(
            self.name,
            canonical_symbol=symbol,
            entry_price=last_close,
            stop_loss=sl,
            target_price=target,
            atr=atr,
            avg_volume=avg_vol,
        )
        return AgentOutput(
            agent_name=self.name,
            status="completed",
            summary=f"Risk score {risk_eval['risk_score']}/100, R:R={risk_eval['risk_to_reward']}, Approved={risk_eval['approved']}.",
            findings=risk_eval,
            evidence=[
                f"Entry {last_close:.2f}, Stop-loss {sl:.2f}, Target {target:.2f}",
                f"Position size example: {risk_eval['position_sizing']['quantity']} units",
            ],
            data_timestamps=[bars[-1].timestamp.isoformat()],
            confidence=88.0,
            limitations=risk_eval.get("violations", []),
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
