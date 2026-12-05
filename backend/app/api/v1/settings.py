"""Application & user settings endpoints (safe public status + preference updates)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserPreferencesUpdate

router = APIRouter(prefix="/settings", tags=["Settings"])

DEFAULT_USER_PREFERENCES: dict[str, object] = {
    "default_exchange": "NSE",
    "default_timeframe": "1D",
    "preferred_ai_provider": "openai",
    "default_capital_inr": 1000000,
    "max_risk_per_trade_pct": 1.5,
    "email_alerts": False,
    "telegram_alerts": False,
}


def _build_settings_payload(current_user: User) -> dict:
    settings = get_settings()
    merged_prefs = {**DEFAULT_USER_PREFERENCES, **(current_user.preferences or {})}
    return {
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "safety": {
            "live_trading_enabled": settings.live_trading_enabled,
            "paper_trading_enabled": settings.paper_trading_enabled,
            "research_disclaimer_required": settings.research_disclaimer_required,
        },
        "ai_providers": settings.configured_ai_providers(),
        "default_ai_provider": settings.default_ai_provider,
        "integrations": {
            "nse_data_feed": bool(settings.nse_data_api_key.strip()),
            "bse_data_feed": bool(settings.bse_data_api_key.strip()),
            "mcx_data_feed": bool(settings.mcx_data_api_key.strip()),
            "news_api": bool(settings.news_api_key.strip()),
            "smtp_email": bool(settings.smtp_host.strip() and settings.smtp_user.strip()),
            "telegram_bot": bool(settings.telegram_bot_token.strip() and settings.telegram_chat_id.strip()),
        },
        "user_preferences": merged_prefs,
    }


@router.get("")
async def get_system_settings(current_user: User = Depends(get_current_user)) -> dict:
    """Return safe public runtime settings, provider readiness, and user preferences."""
    return _build_settings_payload(current_user)


@router.patch("/preferences")
async def update_system_preferences(
    payload: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Persist editable research & risk user preferences and return refreshed settings."""
    merged = {**DEFAULT_USER_PREFERENCES, **(current_user.preferences or {}), **payload.preferences}
    current_user.preferences = merged
    await db.commit()
    await db.refresh(current_user)
    return _build_settings_payload(current_user)
