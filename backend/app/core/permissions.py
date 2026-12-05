"""Role-based access control (RBAC) and agent permission boundaries."""

from enum import Enum


class UserRole(str, Enum):
    VIEWER = "viewer"
    RESEARCHER = "researcher"
    ANALYST = "analyst"
    ADMIN = "admin"


ROLE_PERMISSIONS: dict[UserRole, set[str]] = {
    UserRole.VIEWER: {
        "market:read",
        "scanner:read",
        "research:read",
        "news:read",
        "fundamentals:read",
    },
    UserRole.RESEARCHER: {
        "market:read",
        "scanner:read",
        "scanner:write",
        "research:read",
        "research:run",
        "news:read",
        "fundamentals:read",
        "portfolio:read",
        "portfolio:write",
        "backtest:run",
        "paper_trading:trade",
        "journal:write",
        "alerts:write",
    },
    UserRole.ANALYST: {
        "market:read",
        "scanner:read",
        "scanner:write",
        "research:read",
        "research:run",
        "news:read",
        "fundamentals:read",
        "portfolio:read",
        "portfolio:write",
        "backtest:run",
        "paper_trading:trade",
        "journal:write",
        "alerts:write",
        "risk:configure",
    },
    UserRole.ADMIN: {"*"},
}


AGENT_TOOL_PERMISSIONS: dict[str, set[str]] = {
    "scanner_agent": {"market:read", "instruments:read", "scanner:run", "scanner:save"},
    "technical_agent": {"candles:read", "indicators:calculate", "technical:analyze"},
    "pattern_agent": {"candles:read", "patterns:detect", "breakouts:detect"},
    "news_agent": {"news:read", "news:analyze", "news:save"},
    "fundamental_agent": {"fundamentals:read", "fundamentals:analyze"},
    "market_regime_agent": {"market:read", "regime:classify"},
    "derivatives_agent": {"derivatives:read", "derivatives:analyze"},
    "risk_agent": {"portfolio:read", "risk:calculate", "risk:validate"},
    "portfolio_agent": {"portfolio:read", "portfolio:analyze"},
    "backtesting_agent": {"candles:read", "backtest:run", "backtest:save"},
    "journal_agent": {"journal:read", "journal:analyze"},
    "supervisor_agent": {"workflow:coordinate", "outputs:read", "research:validate", "report:write"},
}

FORBIDDEN_AGENT_TOOLS: set[str] = {
    "live_broker:place_order",
    "live_broker:cancel_order",
    "db:raw_sql",
    "system:exec",
    "portfolio:mutate_live",
}


def has_permission(role: str | UserRole, permission: str) -> bool:
    """Check whether a role grants a given permission."""
    try:
        user_role = UserRole(role)
    except ValueError:
        return False
    perms = ROLE_PERMISSIONS.get(user_role, set())
    return "*" in perms or permission in perms


def is_agent_tool_allowed(agent_name: str, tool_permission: str) -> bool:
    """Enforce strict agent tool boundary and block forbidden execution tools."""
    if tool_permission in FORBIDDEN_AGENT_TOOLS:
        return False
    return tool_permission in AGENT_TOOL_PERMISSIONS.get(agent_name, set())
