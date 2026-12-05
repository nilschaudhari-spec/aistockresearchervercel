"""Tests for health endpoint, JWT authentication, refresh rotation, and RBAC."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(app_client: AsyncClient) -> None:
    resp = await app_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["live_trading_enabled"] is False
    assert data["paper_trading_enabled"] is True


@pytest.mark.asyncio
async def test_register_login_refresh_and_rbac(app_client: AsyncClient) -> None:
    # First user becomes admin
    reg1 = await app_client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@example.com",
            "full_name": "Admin User",
            "password": "StrongPassword123!",
        },
    )
    assert reg1.status_code == 201
    assert reg1.json()["role"] == "admin"

    # Second user becomes researcher
    reg2 = await app_client.post(
        "/api/v1/auth/register",
        json={
            "email": "researcher@example.com",
            "full_name": "Research User",
            "password": "StrongPassword123!",
        },
    )
    assert reg2.status_code == 201
    assert reg2.json()["role"] == "researcher"

    # Login researcher
    login_res = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "researcher@example.com", "password": "StrongPassword123!"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    # Researcher cannot list all users (admin only)
    users_res = await app_client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert users_res.status_code == 403

    # Refresh token rotation
    ref_res = await app_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert ref_res.status_code == 200
    new_tokens = ref_res.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]

    # Reusing rotated refresh token fails
    reuse_res = await app_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reuse_res.status_code == 401

    # Settings endpoint hides secrets and shows safety status
    settings_res = await app_client.get(
        "/api/v1/settings",
        headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
    )
    assert settings_res.status_code == 200
    assert settings_res.json()["safety"]["live_trading_enabled"] is False
