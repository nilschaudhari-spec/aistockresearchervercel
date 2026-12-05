"""Unit tests for Postgres/SQLite async URL normalization (Neon/Render sslmode handling)."""

from app.database.session import prepare_async_database_url


def test_prepare_async_database_url_neon_and_render() -> None:
    neon_url = "postgresql://user:pass@ep-test.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    clean, args = prepare_async_database_url(neon_url)
    assert clean == "postgresql+asyncpg://user:pass@ep-test.aws.neon.tech/neondb"
    assert args == {"ssl": "require"}

    render_url = "postgres://u:p@dpg-123.oregon-postgres.render.com/db?sslmode=require"
    clean2, args2 = prepare_async_database_url(render_url)
    assert clean2 == "postgresql+asyncpg://u:p@dpg-123.oregon-postgres.render.com/db"
    assert args2 == {"ssl": "require"}

    local_pg = "postgresql+asyncpg://postgres:postgres@localhost:5432/app?sslmode=disable"
    clean3, args3 = prepare_async_database_url(local_pg)
    assert clean3 == "postgresql+asyncpg://postgres:postgres@localhost:5432/app"
    assert args3 == {}

    sqlite_url, sqlite_args = prepare_async_database_url("sqlite+aiosqlite:///./stock_researcher.db")
    assert sqlite_url == "sqlite+aiosqlite:///./stock_researcher.db"
    assert sqlite_args == {"check_same_thread": False}
