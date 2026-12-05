"""Market quote snapshots and market regime records."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class MarketSnapshot(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "market_snapshots"

    instrument_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    last_price: Mapped[float] = mapped_column(Float, nullable=False)
    prev_close: Mapped[float] = mapped_column(Float, nullable=False)
    change_pct: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    is_delayed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    quality_score: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)

    __table_args__ = (Index("ix_snapshot_inst_ts", "instrument_id", "timestamp"),)


class MarketRegimeRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "market_regimes"

    exchange: Mapped[str] = mapped_column(String(16), default="NSE", nullable=False, index=True)
    regime: Mapped[str] = mapped_column(String(48), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    breadth_ratio: Mapped[float] = mapped_column(Float, nullable=False)
    volatility_index: Mapped[float] = mapped_column(Float, nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
