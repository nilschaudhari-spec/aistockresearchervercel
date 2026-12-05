"""Shared pytest fixtures for backend unit, integration, and API tests."""

import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

os.environ["APP_ENV"] = "test"
os.environ["LIVE_PUBLIC_FEED_ENABLED"] = "false"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_suite.db"
os.environ["SYNC_DATABASE_URL"] = "sqlite:///./test_suite.db"
os.environ["LIVE_TRADING_ENABLED"] = "false"

from app.core.config import get_settings
from app.database.base import Base
from app.database.session import get_engine, reset_engine
from app.main import create_app


@pytest_asyncio.fixture(scope="function")
async def app_client() -> AsyncGenerator[AsyncClient, None]:
    get_settings.cache_clear()
    reset_engine()
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    reset_engine()
