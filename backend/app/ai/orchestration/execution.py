"""Workflow execution and human approval helpers."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.orchestration.graph import resolve_human_approval, run_research_graph


async def execute_research_workflow(
    db: AsyncSession,
    user_id: str,
    symbol: str,
    request_text: str,
    timeframe: str = "1D",
    research_type: str | None = None,
    include_backtest: bool = True,
    ai_provider: str | None = None,
    require_human_approval: bool = False,
) -> dict:
    return await run_research_graph(
        db=db,
        user_id=user_id,
        symbol=symbol,
        request_text=request_text,
        timeframe=timeframe,
        research_type=research_type,
        include_backtest=include_backtest,
        ai_provider=ai_provider,
        require_human_approval=require_human_approval,
    )


__all__ = ["execute_research_workflow", "resolve_human_approval"]
