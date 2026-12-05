"""News intelligence specialist agent."""

import time
from typing import Any

from app.ai.agents.base_agent import AgentOutput, BaseSpecialistAgent
from app.ai.tools.news_tools import tool_analyze_news


class NewsAgent(BaseSpecialistAgent):
    name = "news_agent"

    async def run(self, context: dict[str, Any]) -> AgentOutput:
        t0 = time.perf_counter()
        db = context.get("db")
        symbol = context["canonical_symbol"]
        if db is None:
            return AgentOutput(
                agent_name=self.name,
                status="partial",
                summary="Database session unavailable for news query.",
                confidence=0.0,
                limitations=["No DB session"],
                execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        res = await tool_analyze_news(self.name, db, symbol)
        ev = [f"{a['title']} ({a['source']}, {a['sentiment_label']})" for a in res["articles"][:5]]
        contradictions = ["Conflicting positive and negative news articles present"] if res["contradictory_news"] else []
        lims = []
        if res["provider_status"]["status"] == "unconfigured":
            lims.append("External live News API key unconfigured; analyzed locally ingested articles only")
        if res["count"] == 0:
            lims.append(f"No news articles stored for {symbol}")
        return AgentOutput(
            agent_name=self.name,
            status="completed" if res["count"] > 0 else "partial",
            summary=f"Analyzed {res['count']} news articles for {symbol} (avg sentiment {res['avg_sentiment_score']}).",
            findings=res,
            evidence=ev,
            data_timestamps=[a["published_at"] for a in res["articles"][:3]],
            confidence=76.0 if res["count"] > 0 else 35.0,
            limitations=lims,
            contradictions=contradictions,
            execution_time_ms=round((time.perf_counter() - t0) * 1000, 2),
        )
