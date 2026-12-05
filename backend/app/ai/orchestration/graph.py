"""LangGraph StateGraph research workflow with MemorySaver checkpointing and human approval."""

import asyncio
from datetime import datetime, timezone
import time
from typing import Any, TypedDict
import uuid

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.base_agent import AgentOutput
from app.ai.memory.memory_service import fetch_prior_research_memory
from app.ai.orchestration.checkpointing import save_workflow_checkpoint
from app.ai.orchestration.routing import classify_research_request
from app.ai.orchestration.state import ResearchWorkflowState
from app.ai.orchestration.validation import validate_evidence_and_detect_conflicts
from app.ai.orchestration.workflows import AGENT_REGISTRY
from app.ai.reports.research_report import build_34_section_research_report
from app.ai.tools.market_data_tools import tool_get_market_snapshot
from app.core.exceptions import NotFoundError
from app.market_data.normalization import normalize_canonical_symbol
from app.models.agent import AgentWorkflowRun
from app.models.research_report import ResearchReportRecord


class GraphRuntimeState(TypedDict, total=False):
    workflow_id: str
    user_id: str
    symbol: str
    canon: str
    request_text: str
    timeframe: str
    research_type: str
    planned_agents: list[str]
    include_backtest: bool
    require_human_approval: bool
    ai_provider: str | None
    bars: list[Any]
    instrument: dict[str, Any]
    freshness: dict[str, Any]
    quality: dict[str, Any]
    prior_memory: list[dict[str, Any]]
    outputs: dict[str, AgentOutput]
    technical_analysis: dict[str, Any]
    pattern_analysis: dict[str, Any]
    news_analysis: dict[str, Any]
    fundamental_analysis: dict[str, Any] | None
    market_regime: dict[str, Any]
    derivatives_analysis: dict[str, Any]
    portfolio_analysis: dict[str, Any] | None
    risk_analysis: dict[str, Any]
    backtest_analysis: dict[str, Any] | None
    validation: dict[str, Any]
    report: dict[str, Any]
    status: str


_langgraph_checkpointer = MemorySaver()


def _build_compiled_graph(db: AsyncSession):
    async def node_classify(state: GraphRuntimeState) -> GraphRuntimeState:
        canon = normalize_canonical_symbol(state["symbol"])
        rtype, planned = classify_research_request(state["request_text"], state.get("research_type"))
        return {"canon": canon, "research_type": rtype, "planned_agents": planned, "status": "running"}

    async def node_data_and_validate(state: GraphRuntimeState) -> GraphRuntimeState:
        canon = state["canon"]
        snapshot = await tool_get_market_snapshot("market_regime_agent", db, canon, state["timeframe"])
        prior = await fetch_prior_research_memory(db, state["user_id"], canon)
        return {
            "bars": snapshot["bars"],
            "instrument": snapshot["instrument"],
            "freshness": snapshot["freshness"],
            "quality": snapshot["quality"],
            "prior_memory": prior,
        }

    async def node_parallel_specialists(state: GraphRuntimeState) -> GraphRuntimeState:
        context = {
            "canonical_symbol": state["canon"],
            "timeframe": state["timeframe"],
            "bars": state["bars"],
            "db": db,
            "user_id": state["user_id"],
            "prior_memory": state["prior_memory"],
            "ai_provider": state.get("ai_provider"),
        }
        planned = state["planned_agents"]
        cpu_agents = [
            a for a in planned
            if a in ("market_regime_agent", "technical_agent", "pattern_agent", "derivatives_agent")
        ]
        db_agents = [a for a in planned if a in ("news_agent", "fundamental_agent", "portfolio_agent")]

        cpu_results = await asyncio.gather(*[AGENT_REGISTRY[a].run(context) for a in cpu_agents])
        outputs: dict[str, AgentOutput] = dict(zip(cpu_agents, cpu_results))
        for a in db_agents:
            outputs[a] = await AGENT_REGISTRY[a].run(context)

        return {
            "outputs": outputs,
            "technical_analysis": outputs["technical_agent"].findings if "technical_agent" in outputs else {},
            "pattern_analysis": outputs["pattern_agent"].findings if "pattern_agent" in outputs else {},
            "news_analysis": outputs["news_agent"].findings if "news_agent" in outputs else {},
            "fundamental_analysis": (outputs["fundamental_agent"].findings or None) if "fundamental_agent" in outputs else None,
            "market_regime": outputs["market_regime_agent"].findings if "market_regime_agent" in outputs else {},
            "derivatives_analysis": outputs["derivatives_agent"].findings if "derivatives_agent" in outputs else {},
            "portfolio_analysis": (outputs["portfolio_agent"].findings or None) if "portfolio_agent" in outputs else None,
        }

    async def node_risk_and_backtest(state: GraphRuntimeState) -> GraphRuntimeState:
        outputs = dict(state["outputs"])
        base_ctx = {
            "canonical_symbol": state["canon"],
            "timeframe": state["timeframe"],
            "bars": state["bars"],
            "db": db,
            "user_id": state["user_id"],
            "technical_findings": state["technical_analysis"],
        }
        outputs["risk_agent"] = await AGENT_REGISTRY["risk_agent"].run(base_ctx)
        backtest_analysis = None
        if state["include_backtest"] or state["research_type"] == "backtest_validation":
            outputs["backtesting_agent"] = await AGENT_REGISTRY["backtesting_agent"].run(base_ctx)
            backtest_analysis = outputs["backtesting_agent"].findings or None
        return {
            "outputs": outputs,
            "risk_analysis": outputs["risk_agent"].findings,
            "backtest_analysis": backtest_analysis,
        }

    async def node_validate_and_supervisor(state: GraphRuntimeState) -> GraphRuntimeState:
        outputs = dict(state["outputs"])
        val = validate_evidence_and_detect_conflicts(outputs, state["freshness"], state["quality"])
        sup_ctx = {
            "canonical_symbol": state["canon"],
            "timeframe": state["timeframe"],
            "agent_outputs": outputs,
            "contradictions": val["contradictions"],
            "missing_data": val["missing_data"],
            "ai_provider": state.get("ai_provider"),
        }
        outputs["supervisor_agent"] = await AGENT_REGISTRY["supervisor_agent"].run(sup_ctx)

        wf_state = ResearchWorkflowState(
            workflow_id=state["workflow_id"],
            user_id=state["user_id"],
            request=state["request_text"],
            instrument_symbol=state["canon"],
            instruments=[state["canon"]],
            timeframe=state["timeframe"],
            research_type=state["research_type"],
            instrument=state["instrument"],
            freshness=state["freshness"],
            market_data_quality=state["quality"],
            technical_analysis=state["technical_analysis"],
            pattern_analysis=state["pattern_analysis"],
            news_analysis=state["news_analysis"],
            fundamental_analysis=state["fundamental_analysis"],
            market_regime=state["market_regime"],
            derivatives_analysis=state["derivatives_analysis"],
            risk_analysis=state["risk_analysis"],
            portfolio_analysis=state["portfolio_analysis"],
            backtest_analysis=state["backtest_analysis"],
            agent_outputs={k: v.model_dump(mode="json") for k, v in outputs.items()},
            evidence=val["evidence"],
            contradictions=val["contradictions"],
            missing_data=val["missing_data"],
            validation_results=val,
            status="awaiting_human_approval" if state.get("require_human_approval") else "completed",
        )
        report = build_34_section_research_report(wf_state.model_dump())
        return {
            "outputs": outputs,
            "validation": val,
            "report": report,
            "status": wf_state.status,
        }

    builder = StateGraph(GraphRuntimeState)
    builder.add_node("classify", node_classify)
    builder.add_node("retrieve_and_validate", node_data_and_validate)
    builder.add_node("parallel_specialists", node_parallel_specialists)
    builder.add_node("risk_and_backtest", node_risk_and_backtest)
    builder.add_node("supervisor_and_report", node_validate_and_supervisor)

    builder.add_edge(START, "classify")
    builder.add_edge("classify", "retrieve_and_validate")
    builder.add_edge("retrieve_and_validate", "parallel_specialists")
    builder.add_edge("parallel_specialists", "risk_and_backtest")
    builder.add_edge("risk_and_backtest", "supervisor_and_report")
    builder.add_edge("supervisor_and_report", END)

    return builder.compile(checkpointer=_langgraph_checkpointer)


async def run_research_graph(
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
    """Execute multi-agent research graph via LangGraph StateGraph + MemorySaver."""
    t_start = time.perf_counter()
    wf_id = str(uuid.uuid4())
    graph = _build_compiled_graph(db)

    initial: GraphRuntimeState = {
        "workflow_id": wf_id,
        "user_id": user_id,
        "symbol": symbol,
        "request_text": request_text,
        "timeframe": timeframe,
        "research_type": research_type or "",
        "include_backtest": include_backtest,
        "require_human_approval": require_human_approval,
        "ai_provider": ai_provider,
    }

    final_state = await graph.ainvoke(
        initial,
        config={"configurable": {"thread_id": wf_id}},
    )

    elapsed_ms = round((time.perf_counter() - t_start) * 1000, 2)
    outputs: dict[str, AgentOutput] = final_state["outputs"]
    report: dict[str, Any] = final_state["report"]
    status = final_state["status"]
    canon = final_state["canon"]

    await save_workflow_checkpoint(
        db=db,
        workflow_id=wf_id,
        user_id=user_id,
        request_text=request_text,
        canonical_symbol=canon,
        research_type=final_state["research_type"],
        status=status,
        execution_ms=elapsed_ms,
        state_snapshot={
            "status": status,
            "research_score": report["31_research_score"],
            "risk_score": report["32_risk_score"],
            "pending_report": report if status == "awaiting_human_approval" else None,
            "exchange": final_state["instrument"].get("exchange", "NSE"),
            "timeframe": timeframe,
        },
        agent_outputs=outputs,
    )

    report_id: str | None = None
    if status == "completed":
        rep_record = ResearchReportRecord(
            user_id=user_id,
            workflow_id=wf_id,
            canonical_symbol=canon,
            exchange=final_state["instrument"].get("exchange", "NSE"),
            timeframe=timeframe,
            research_score=report["31_research_score"],
            risk_score=report["32_risk_score"],
            report_json=report,
        )
        db.add(rep_record)
        await db.commit()
        await db.refresh(rep_record)
        report_id = rep_record.id

    return {
        "report_id": report_id,
        "workflow_id": wf_id,
        "status": status,
        "execution_ms": elapsed_ms,
        "agent_outputs": {k: v.model_dump(mode="json") for k, v in outputs.items()},
        "report": report,
    }


async def resolve_human_approval(
    db: AsyncSession,
    user_id: str,
    workflow_id: str,
    approved: bool,
    reviewer_notes: str = "",
) -> dict:
    """Approve or reject a workflow paused in awaiting_human_approval."""
    wf = (
        await db.execute(
            select(AgentWorkflowRun).where(
                AgentWorkflowRun.id == workflow_id,
                AgentWorkflowRun.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if wf is None:
        raise NotFoundError("Workflow run not found")

    snap = dict(wf.state_snapshot or {})
    if wf.status != "awaiting_human_approval":
        return {"workflow_id": wf.id, "status": wf.status, "report_id": snap.get("report_id")}

    if not approved:
        wf.status = "rejected_by_human"
        snap["status"] = wf.status
        snap["reviewer_notes"] = reviewer_notes
        wf.state_snapshot = snap
        await db.commit()
        return {"workflow_id": wf.id, "status": wf.status, "report_id": None}

    report = snap.get("pending_report") or {}
    rep_record = ResearchReportRecord(
        user_id=user_id,
        workflow_id=wf.id,
        canonical_symbol=wf.canonical_symbol,
        exchange=snap.get("exchange", "NSE"),
        timeframe=snap.get("timeframe", "1D"),
        research_score=float(snap.get("research_score", 50.0)),
        risk_score=float(snap.get("risk_score", 50.0)),
        report_json=report,
    )
    db.add(rep_record)
    await db.commit()
    await db.refresh(rep_record)

    wf.status = "completed"
    snap["status"] = "completed"
    snap["report_id"] = rep_record.id
    snap["reviewer_notes"] = reviewer_notes
    snap.pop("pending_report", None)
    wf.state_snapshot = snap
    await db.commit()
    return {"workflow_id": wf.id, "status": wf.status, "report_id": rep_record.id}
