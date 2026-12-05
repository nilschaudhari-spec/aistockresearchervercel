"""Admin dashboard, audit log, and compliance status endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.core.config import get_settings
from app.database.session import get_db
from app.models.agent import AgentWorkflowRun
from app.models.audit import AuditLog
from app.models.candle import Candle
from app.models.instrument import Instrument
from app.models.research_report import ResearchReportRecord
from app.models.user import User
from app.services.market_data_service import (
    generate_sample_ohlcv,
    get_providers_health,
    ingest_symbol_candles,
    sync_tracked_live_market_data,
)
from app.services.instrument_service import ensure_default_instruments

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/overview")
async def admin_overview(
    _: User = Depends(require_permission("*")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    settings = get_settings()
    users_count = (await db.execute(select(func.count(User.id)))).scalar_one()
    inst_count = (await db.execute(select(func.count(Instrument.id)))).scalar_one()
    reports_count = (await db.execute(select(func.count(ResearchReportRecord.id)))).scalar_one()
    workflows_count = (await db.execute(select(func.count(AgentWorkflowRun.id)))).scalar_one()
    return {
        "users": users_count,
        "instruments": inst_count,
        "research_reports": reports_count,
        "agent_workflows": workflows_count,
        "safety": {
            "live_trading_enabled": settings.live_trading_enabled,
            "paper_trading_enabled": settings.paper_trading_enabled,
        },
        "providers": [p.model_dump() for p in await get_providers_health()],
    }


@router.get("/audit-logs")
async def get_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    _: User = Depends(require_permission("*")),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    rows = (
        await db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
    ).scalars().all()
    return [
        {
            "id": r.id,
            "user_id": r.user_id,
            "event_type": r.event_type,
            "resource": r.resource,
            "action": r.action,
            "status": r.status,
            "correlation_id": r.correlation_id,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.post("/seed-sample-market-data")
async def seed_sample_market_data(
    _: User = Depends(require_permission("*")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Sync real market OHLCV & quotes when live public feeds are enabled (or test fixtures in APP_ENV=test)."""
    settings = get_settings()
    if settings.live_public_feed_enabled and settings.app_env != "test":
        await db.execute(delete(Candle).where(Candle.provider == "local_historical_fixture"))
        await db.commit()
        res = await sync_tracked_live_market_data(db)
        return {
            "mode": "live_market_sync",
            "seeded_symbols": res["synced_symbols"],
            "candles_inserted": res["candles_inserted"],
        }

    await ensure_default_instruments(db)
    targets = [
        ("NSE:RELIANCE", 2520.0),
        ("NSE:TCS", 3920.0),
        ("NSE:HDFCBANK", 1680.0),
        ("NSE:INFY", 1740.0),
        ("NSE:NIFTY50", 24400.0),
        ("MCX:GOLD", 76500.0),
    ]
    total_inserted = 0
    for sym, px in targets:
        bars = generate_sample_ohlcv(sym, days=90, start_price=px)
        inserted, _ = await ingest_symbol_candles(db, sym, "1D", bars)
        total_inserted += inserted
    return {
        "mode": "test_fixture",
        "seeded_symbols": len(targets),
        "candles_inserted": total_inserted,
    }
