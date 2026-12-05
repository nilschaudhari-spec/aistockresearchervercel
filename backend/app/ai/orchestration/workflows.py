"""Workflow definitions for Supervisor + Parallel Specialist Agents."""

from app.ai.agents.backtesting_agent import BacktestingAgent
from app.ai.agents.base_agent import BaseSpecialistAgent
from app.ai.agents.derivatives_agent import DerivativesAgent
from app.ai.agents.fundamental_agent import FundamentalAgent
from app.ai.agents.journal_agent import JournalAgent
from app.ai.agents.market_regime_agent import MarketRegimeAgent
from app.ai.agents.news_agent import NewsAgent
from app.ai.agents.pattern_agent import PatternAgent
from app.ai.agents.portfolio_agent import PortfolioAgent
from app.ai.agents.risk_agent import RiskAgent
from app.ai.agents.scanner_agent import ScannerAgent
from app.ai.agents.supervisor_agent import SupervisorAgent

AGENT_REGISTRY: dict[str, BaseSpecialistAgent] = {
    "scanner_agent": ScannerAgent(),
    "technical_agent": TechnicalAgent() if False else __import__("app.ai.agents.technical_agent", fromlist=["TechnicalAgent"]).TechnicalAgent(),
    "pattern_agent": PatternAgent(),
    "news_agent": NewsAgent(),
    "fundamental_agent": FundamentalAgent(),
    "market_regime_agent": MarketRegimeAgent(),
    "derivatives_agent": DerivativesAgent(),
    "risk_agent": RiskAgent(),
    "portfolio_agent": PortfolioAgent(),
    "backtesting_agent": BacktestingAgent(),
    "journal_agent": JournalAgent(),
    "supervisor_agent": SupervisorAgent(),
}


def get_registered_agents() -> list[dict]:
    return [{"name": name, "class": agent.__class__.__name__} for name, agent in AGENT_REGISTRY.items()]
