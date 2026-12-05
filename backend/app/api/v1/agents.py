"""AI Agents registry, provider status, and workflow log API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.orchestration.workflows import get_registered_agents
from app.ai.providers.registry import get_llm_registry
from app.api.deps import get_current_user
from app.core.permissions import AGENT_TOOL_PERMISSIONS, FORBIDDEN_AGENT_TOOLS
from app.database.session import get_db
from app.models.user import User
from app.schemas.agent import AgentWorkflowOut
from app.services.research_service import get_workflow_logs, list_agent_workflows

router = APIRouter(prefix="/agents", tags=["AI Agents"])


@router.get("")
async def list_agents(_: User = Depends(get_current_user)) -> dict:
    return {
        "agents": get_registered_agents(),
        "permissions": {k: sorted(v) for k, v in AGENT_TOOL_PERMISSIONS.items()},
        "forbidden_tools": sorted(FORBIDDEN_AGENT_TOOLS),
        "llm_providers": get_llm_registry().status_all(),
    }


@router.get("/workflows", response_model=list[AgentWorkflowOut])
async def get_workflows(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_agent_workflows(db, current_user.id)


@router.get("/workflows/{workflow_id}/logs")
async def get_logs(
    workflow_id: str,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    logs = await get_workflow_logs(db, workflow_id)
    return [
        {
            "id": l.id,
            "agent_name": l.agent_name,
            "status": l.status,
            "confidence": l.confidence,
            "execution_ms": l.execution_ms,
            "output": l.output_json,
        }
        for l in logs
    ]
