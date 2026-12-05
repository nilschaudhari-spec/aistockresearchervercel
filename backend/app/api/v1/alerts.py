"""Alerts API routes."""

from datetime import datetime

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.user import User
from app.services.alert_service import create_alert_rule, evaluate_price_alert, list_alert_rules

router = APIRouter(prefix="/alerts", tags=["Alerts"])


class AlertCreate(BaseModel):
    canonical_symbol: str
    alert_type: str = Field(pattern="^(price_above|price_below|pct_change|rsi|macd|supertrend|pattern|breakout|news|oi|risk)$")
    threshold: float | None = None
    condition: dict = Field(default_factory=dict)
    cooldown_minutes: int = Field(default=30, ge=1, le=1440)
    channels: list[str] = Field(default_factory=lambda: ["web"])


class AlertOut(BaseModel):
    id: str
    canonical_symbol: str
    alert_type: str
    threshold: float | None
    cooldown_minutes: int
    channels: list[str]
    is_active: bool
    last_triggered_at: datetime | None

    model_config = {"from_attributes": True}


@router.post("", response_model=AlertOut, status_code=status.HTTP_201_CREATED)
async def create_alert(
    payload: AlertCreate,
    current_user: User = Depends(require_permission("alerts:write")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_alert_rule(
        db,
        user_id=current_user.id,
        canonical_symbol=payload.canonical_symbol,
        alert_type=payload.alert_type,
        threshold=payload.threshold,
        condition=payload.condition,
        cooldown_minutes=payload.cooldown_minutes,
        channels=payload.channels,
    )


@router.get("", response_model=list[AlertOut])
async def get_alerts(
    current_user: User = Depends(require_permission("market:read")),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_alert_rules(db, current_user.id)


@router.post("/evaluate-sample")
async def evaluate_alerts_now(
    symbol: str,
    price: float,
    change_pct: float = 0.0,
    current_user: User = Depends(require_permission("alerts:write")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    rules = await list_alert_rules(db, current_user.id)
    fired = 0
    for r in rules:
        if r.canonical_symbol == symbol.upper() and r.is_active:
            if await evaluate_price_alert(db, r, price, change_pct):
                fired += 1
    return {"evaluated": len(rules), "triggered": fired}
