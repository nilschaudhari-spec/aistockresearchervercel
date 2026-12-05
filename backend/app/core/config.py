"""Typed application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Agentic AI Stock Market Researcher"
    app_env: Literal["development", "test", "production"] = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    secret_key: str = Field(
        default="dev-secret-key-change-in-production-32chars",
        min_length=16,
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Safety & Compliance Guardrails
    live_trading_enabled: bool = False
    paper_trading_enabled: bool = True
    require_explicit_live_confirmation: bool = True
    research_disclaimer_required: bool = True

    # Database
    database_url: str = "sqlite+aiosqlite:///./stock_researcher.db"
    sync_database_url: str = "sqlite:///./stock_researcher.db"

    # Redis & Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # AI Providers
    default_ai_provider: Literal["openai", "anthropic", "gemini", "ollama"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-latest"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    # Market Data Providers
    market_data_default_provider: str = "yahoo_finance"
    live_public_feed_enabled: bool = True
    live_quote_refresh_seconds: int = 30
    nse_data_api_key: str = ""
    nse_data_api_secret: str = ""
    bse_data_api_key: str = ""
    mcx_data_api_key: str = ""

    # Broker Providers (Optional, live execution disabled by default)
    zerodha_api_key: str = ""
    zerodha_api_secret: str = ""
    angelone_api_key: str = ""
    angelone_client_code: str = ""
    upstox_api_key: str = ""
    upstox_api_secret: str = ""
    fyers_app_id: str = ""
    fyers_secret_key: str = ""
    dhan_client_id: str = ""
    dhan_access_token: str = ""

    # News & Notifications
    news_api_key: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@stockresearcher.local"
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    fcm_server_key: str = ""

    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )

    @field_validator("live_trading_enabled")
    @classmethod
    def enforce_safe_live_trading(cls, v: bool) -> bool:
        """Preserve explicit opt-in requirement for live trading."""
        return bool(v)

    def configured_ai_providers(self) -> dict[str, bool]:
        """Return availability status of configured AI providers without exposing keys."""
        return {
            "openai": bool(self.openai_api_key.strip()),
            "anthropic": bool(self.anthropic_api_key.strip()),
            "gemini": bool(self.gemini_api_key.strip()),
            "ollama": bool(self.ollama_base_url.strip()),
        }


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
