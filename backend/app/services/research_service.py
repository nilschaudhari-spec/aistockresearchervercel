"""Research workflow and report persistence service."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.orchestration.execution import execute_research_workflow, resolve_human_approval
from app.ai.reports.market_report import build_market_summary_report
from app.audit.audit_service import AuditService
from app.audit.events import RESEARCH_WORKFLOW_RUN
from app.core.exceptions import NotFoundError
from app.market_regime.classifier import classify_market_regime
from app.models.agent import AgentTaskLog, AgentWorkflowRun
from app.models.research_report import ResearchReportRecord
from app.schemas.research import ResearchRunRequest
from app.schemas.scanner import ScannerRunRequest
from app.services.scanner_service import run_market_scan
from app.websocket.manager import ws_manager


async def run_and_persist_research(
    db: AsyncSession, user_id: str, payload: ResearchRunRequest
) -> dict:
    result = await execute_research_workflow(
        db=db,
        user_id=user_id,
        symbol=payload.canonical_symbol,
        request_text=payload.request_text,
        timeframe=payload.timeframe,
        research_type=payload.research_type,
        include_backtest=payload.include_backtest,
        ai_provider=payload.ai_provider,
        require_human_approval=payload.require_human_approval,
    )
    await AuditService.record(
        db,
        RESEARCH_WORKFLOW_RUN,
        "research",
        "generate_report",
        user_id=user_id,
        details={
            "symbol": payload.canonical_symbol,
            "report_id": result["report_id"],
            "status": result["status"],
        },
    )
    await ws_manager.broadcast(
        {
            "type": "research_completed",
            "workflow_id": result["workflow_id"],
            "canonical_symbol": payload.canonical_symbol,
            "status": result["status"],
            "research_score": result["report"]["31_research_score"],
        }
    )
    return result


async def approve_research_workflow(
    db: AsyncSession, user_id: str, workflow_id: str, approved: bool, reviewer_notes: str = ""
) -> dict:
    res = await resolve_human_approval(db, user_id, workflow_id, approved, reviewer_notes)
    await AuditService.record(
        db,
        RESEARCH_WORKFLOW_RUN,
        "research",
        "human_approval" if approved else "human_rejection",
        user_id=user_id,
        details={"workflow_id": workflow_id, "approved": approved},
    )
    return res


async def generate_market_summary(db: AsyncSession) -> dict:
    scan = await run_market_scan(db, ScannerRunRequest(page=1, page_size=50))
    items = [r.model_dump(mode="json") for r in scan.results]
    sorted_by_chg = sorted(items, key=lambda x: x["change_pct"], reverse=True)
    sector_rets: dict[str, list[float]] = {}
    for it in items:
        sector_rets.setdefault(it["sector"], []).append(float(it["change_pct"]))
    regime = classify_market_regime(
        index_closes=[it["price"] for it in items],
        constituent_changes_pct=[it["change_pct"] for it in items],
        sector_returns=sector_rets,
    )
    return build_market_summary_report(
        regime=regime,
        top_gainers=sorted_by_chg[:5],
        top_losers=list(reversed(sorted_by_chg[-5:])) if sorted_by_chg else [],
        scanner_highlights=items[:10],
    )


async def list_research_reports(db: AsyncSession, user_id: str) -> list[ResearchReportRecord]:
    return list(
        (
            await db.execute(
                select(ResearchReportRecord)
                .where(ResearchReportRecord.user_id == user_id)
                .order_by(ResearchReportRecord.created_at.desc())
            )
        )
        .scalars()
        .all()
    )


async def get_research_report(
    db: AsyncSession, user_id: str, report_id: str
) -> ResearchReportRecord:
    rec = (
        await db.execute(
            select(ResearchReportRecord).where(
                ResearchReportRecord.id == report_id,
                ResearchReportRecord.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if rec is None:
        raise NotFoundError("Research report not found")
    return rec


async def list_agent_workflows(db: AsyncSession, user_id: str) -> list[AgentWorkflowRun]:
    return list(
        (
            await db.execute(
                select(AgentWorkflowRun)
                .where(AgentWorkflowRun.user_id == user_id)
                .order_by(AgentWorkflowRun.created_at.desc())
            )
        )
        .scalars()
        .all()
    )


async def get_workflow_logs(db: AsyncSession, workflow_id: str) -> list[AgentTaskLog]:
    return list(
        (
            await db.execute(
                select(AgentTaskLog)
                .where(AgentTaskLog.workflow_id == workflow_id)
                .order_by(AgentTaskLog.created_at.asc())
            )
        )
        .scalars()
        .all()
    )
