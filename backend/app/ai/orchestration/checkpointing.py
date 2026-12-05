"""Workflow state checkpointing to database."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.base_agent import AgentOutput
from app.models.agent import AgentTaskLog, AgentWorkflowRun


async def save_workflow_checkpoint(
    db: AsyncSession,
    workflow_id: str,
    user_id: str,
    request_text: str,
    canonical_symbol: str,
    research_type: str,
    status: str,
    execution_ms: float,
    state_snapshot: dict,
    agent_outputs: dict[str, AgentOutput],
) -> AgentWorkflowRun:
    existing = (
        await db.execute(select(AgentWorkflowRun).where(AgentWorkflowRun.id == workflow_id))
    ).scalar_one_or_none()

    if existing is None:
        run = AgentWorkflowRun(
            id=workflow_id,
            user_id=user_id,
            request_text=request_text,
            canonical_symbol=canonical_symbol,
            research_type=research_type,
            status=status,
            execution_ms=execution_ms,
            state_snapshot=state_snapshot,
        )
        db.add(run)
    else:
        existing.status = status
        existing.execution_ms = execution_ms
        existing.state_snapshot = state_snapshot
        run = existing

    for name, out in agent_outputs.items():
        db.add(
            AgentTaskLog(
                workflow_id=workflow_id,
                agent_name=name,
                status=out.status,
                confidence=out.confidence,
                execution_ms=out.execution_time_ms,
                output_json=out.model_dump(mode="json"),
            )
        )

    await db.commit()
    return run
