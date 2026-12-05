"""News intelligence and financial fundamental models."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class NewsArticle(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "news_articles"

    content_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source: Mapped[str] = mapped_column(String(120), nullable=False)
    url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(48), default="general", nullable=False)
    sentiment_label: Mapped[str] = mapped_column(String(16), default="neutral", nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    credibility_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    impact_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    symbols: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    sectors: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class FundamentalRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "fundamental_records"

    instrument_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    period_label: Mapped[str] = mapped_column(String(32), nullable=False)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    fundamental_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
