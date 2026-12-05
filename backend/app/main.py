"""FastAPI application entrypoint."""

import asyncio
from contextlib import asynccontextmanager, suppress
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from sqlalchemy import delete

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import CorrelationAndSecurityMiddleware
from app.database.session import get_session_factory, init_db
from app.models.candle import Candle
from app.services.market_data_service import (
    DEFAULT_TRACKED_SYMBOLS,
    fetch_symbol_quote,
    sync_tracked_live_market_data,
)
from app.utils.market_calendar import get_market_session, now_ist
from app.websocket.endpoints import ws_router
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)


async def _live_market_updater_loop() -> None:
    """Periodically sync real NSE/BSE/commodity prices and broadcast live WebSocket ticks."""
    settings = get_settings()
    session_factory = get_session_factory()
    refresh_interval = max(10, settings.live_quote_refresh_seconds)

    # Purge any leftover synthetic fixture candles on boot and sync real market history
    try:
        async with session_factory() as db:
            await db.execute(delete(Candle).where(Candle.provider == "local_historical_fixture"))
            await db.commit()
            await sync_tracked_live_market_data(db)
    except Exception as exc:
        logger.warning("Initial live market sync failed: %s", exc)

    while True:
        await asyncio.sleep(refresh_interval)
        try:
            quotes_payload = []
            async with session_factory() as db:
                for sym in DEFAULT_TRACKED_SYMBOLS:
                    q = await fetch_symbol_quote(db, sym, force_refresh=True)
                    if q is not None:
                        quotes_payload.append(q.model_dump(mode="json"))
            if quotes_payload and ws_manager.active_connections:
                await ws_manager.broadcast(
                    {
                        "type": "quote_update",
                        "timestamp": now_ist().isoformat(),
                        "quotes": quotes_payload,
                    }
                )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("Periodic live quote refresh error: %s", exc)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    await init_db()
    settings = get_settings()
    updater_task: asyncio.Task | None = None
    if settings.live_public_feed_enabled and settings.app_env != "test":
        updater_task = asyncio.create_task(_live_market_updater_loop())
    try:
        yield
    finally:
        if updater_task is not None:
            updater_task.cancel()
            with suppress(asyncio.CancelledError):
                await updater_task


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Agentic AI Stock Market Researcher for NSE, BSE, and MCX",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(CorrelationAndSecurityMiddleware)
    register_exception_handlers(app)

    @app.get("/health", tags=["Health"])
    async def health() -> dict:
        return {
            "status": "ok",
            "app": settings.app_name,
            "environment": settings.app_env,
            "live_trading_enabled": settings.live_trading_enabled,
            "paper_trading_enabled": settings.paper_trading_enabled,
            "live_public_feed_enabled": settings.live_public_feed_enabled,
            "ist_time": now_ist().isoformat(),
            "nse_session": get_market_session(exchange="NSE"),
            "mcx_session": get_market_session(exchange="MCX"),
        }

    @app.get("/metrics", tags=["Monitoring"], response_class=PlainTextResponse)
    async def prometheus_metrics() -> str:
        live_val = 1 if settings.live_trading_enabled else 0
        paper_val = 1 if settings.paper_trading_enabled else 0
        ws_count = len(ws_manager.active_connections)
        lines = [
            "# HELP stock_researcher_live_trading_enabled Whether live trading is enabled (0=disabled)",
            "# TYPE stock_researcher_live_trading_enabled gauge",
            f"stock_researcher_live_trading_enabled {live_val}",
            "# HELP stock_researcher_paper_trading_enabled Whether paper trading is enabled",
            "# TYPE stock_researcher_paper_trading_enabled gauge",
            f"stock_researcher_paper_trading_enabled {paper_val}",
            "# HELP stock_researcher_ws_connections Active WebSocket connections",
            "# TYPE stock_researcher_ws_connections gauge",
            f"stock_researcher_ws_connections {ws_count}",
        ]
        return "\n".join(lines) + "\n"

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    app.include_router(ws_router)
    return app


app = create_app()
