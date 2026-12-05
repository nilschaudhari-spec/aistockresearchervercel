"""SQLAlchemy declarative base and common column mixins."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    """Generate canonical string UUIDv4."""
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Base ORM class."""


class TimestampMixin:
    """Timezone-aware created_at and updated_at columns."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class UUIDPrimaryKeyMixin:
    """UUID string primary key for cross-dialect (PostgreSQL + SQLite) portability."""

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
