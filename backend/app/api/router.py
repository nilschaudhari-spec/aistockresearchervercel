"""API v1 router registration."""

from fastapi import APIRouter

from app.api.v1 import (
    admin,
    agents,
    alerts,
    auth,
    backtesting,
    fundamentals,
    instruments,
    market_data,
    news,
    notifications,
    paper_trading,
    patterns,
    portfolio,
    research,
    risk,
    scanner,
    settings,
    strategies,
    technical_analysis,
    trade_journal,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(settings.router)
api_router.include_router(instruments.router)
api_router.include_router(market_data.router)
api_router.include_router(technical_analysis.router)
api_router.include_router(patterns.router)
api_router.include_router(scanner.router)
api_router.include_router(news.router)
api_router.include_router(fundamentals.router)
api_router.include_router(portfolio.router)
api_router.include_router(portfolio.watchlists_router)
api_router.include_router(risk.router)
api_router.include_router(strategies.router)
api_router.include_router(backtesting.router)
api_router.include_router(paper_trading.router)
api_router.include_router(trade_journal.router)
api_router.include_router(research.router)
api_router.include_router(agents.router)
api_router.include_router(alerts.router)
api_router.include_router(notifications.router)
api_router.include_router(admin.router)
