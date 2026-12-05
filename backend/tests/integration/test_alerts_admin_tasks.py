"""Integration tests for Alerts cooldown/deduplication, Notifications, Admin, and Indian calendar tasks."""

from datetime import date

import pytest
from httpx import AsyncClient

from app.tasks.market_tasks import pre_market_check
from app.utils.market_calendar import is_trading_day


@pytest.mark.asyncio
async def test_alerts_notifications_admin_and_calendar(app_client: AsyncClient) -> None:
    assert is_trading_day(date(2026, 1, 26)) is False  # Republic Day
    assert is_trading_day(date(2026, 11, 28)) is False  # Saturday

    # Task executes cleanly
    task_res = pre_market_check()
    assert "skipped" in task_res

    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "admin2@example.com", "full_name": "Admin Two", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "admin2@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Seed sample market data via Admin endpoint
    seed_res = await app_client.post("/api/v1/admin/seed-sample-market-data", headers=headers)
    assert seed_res.status_code == 200
    assert seed_res.json()["seeded_symbols"] == 6

    # Admin overview & audit logs
    ov = await app_client.get("/api/v1/admin/overview", headers=headers)
    assert ov.status_code == 200
    assert ov.json()["safety"]["live_trading_enabled"] is False

    logs = await app_client.get("/api/v1/admin/audit-logs", headers=headers)
    assert logs.status_code == 200
    assert len(logs.json()) >= 1

    # Alert creation + trigger + cooldown dedup
    al = await app_client.post(
        "/api/v1/alerts",
        json={"canonical_symbol": "NSE:RELIANCE", "alert_type": "price_above", "threshold": 2500.0, "cooldown_minutes": 60},
        headers=headers,
    )
    assert al.status_code == 201

    eval1 = await app_client.post(
        "/api/v1/alerts/evaluate-sample?symbol=NSE:RELIANCE&price=2550.0",
        headers=headers,
    )
    assert eval1.status_code == 200
    assert eval1.json()["triggered"] == 1

    # Second immediate evaluation blocked by cooldown
    eval2 = await app_client.post(
        "/api/v1/alerts/evaluate-sample?symbol=NSE:RELIANCE&price=2560.0",
        headers=headers,
    )
    assert eval2.json()["triggered"] == 0

    notifs = await app_client.get("/api/v1/notifications", headers=headers)
    assert notifs.status_code == 200
    assert len(notifs.json()) == 1

    chan = await app_client.get("/api/v1/notifications/channels/status", headers=headers)
    assert chan.status_code == 200

    # Settings retrieval & preference persistence
    st = await app_client.get("/api/v1/settings", headers=headers)
    assert st.status_code == 200
    assert st.json()["safety"]["live_trading_enabled"] is False
    assert "user_preferences" in st.json()

    upd = await app_client.patch(
        "/api/v1/settings/preferences",
        json={"preferences": {"default_exchange": "BSE", "max_risk_per_trade_pct": 1.0}},
        headers=headers,
    )
    assert upd.status_code == 200
    assert upd.json()["user_preferences"]["default_exchange"] == "BSE"
    assert upd.json()["user_preferences"]["max_risk_per_trade_pct"] == 1.0
