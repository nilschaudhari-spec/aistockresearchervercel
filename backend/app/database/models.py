"""Central import of all ORM models for Alembic metadata discovery."""

from app.database.base import Base
from app.models.agent import AgentTaskLog, AgentWorkflowRun
from app.models.alert import AlertRule, NotificationRecord
from app.models.audit import AuditLog
from app.models.backtest import BacktestRun
from app.models.candle import Candle
from app.models.instrument import Instrument
from app.models.journal import TradeJournalEntry
from app.models.market_snapshot import MarketRegimeRecord, MarketSnapshot
from app.models.news import FundamentalRecord, NewsArticle
from app.models.paper_trade import PaperAccount, PaperOrder, PaperPosition
from app.models.pattern import SavedScanProfile
from app.models.portfolio import (
    Portfolio,
    PortfolioHolding,
    PortfolioTransaction,
    Watchlist,
)
from app.models.research_report import ResearchReportRecord, RiskAssessmentRecord
from app.models.strategy import Strategy
from app.models.technical_signal import DetectedPattern, TechnicalSignal
from app.models.user import RefreshToken, User

__all__ = [
    "Base",
    "User",
    "RefreshToken",
    "Instrument",
    "Candle",
    "MarketSnapshot",
    "MarketRegimeRecord",
    "TechnicalSignal",
    "DetectedPattern",
    "SavedScanProfile",
    "NewsArticle",
    "FundamentalRecord",
    "Portfolio",
    "PortfolioHolding",
    "PortfolioTransaction",
    "Watchlist",
    "PaperAccount",
    "PaperOrder",
    "PaperPosition",
    "Strategy",
    "BacktestRun",
    "TradeJournalEntry",
    "AlertRule",
    "NotificationRecord",
    "AgentWorkflowRun",
    "AgentTaskLog",
    "ResearchReportRecord",
    "RiskAssessmentRecord",
    "AuditLog",
]
