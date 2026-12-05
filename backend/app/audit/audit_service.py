"""Audit logging service for compliance and operational traceability."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import correlation_id_ctx
from app.models.audit import AuditLog


class AuditService:
    """Persist structured audit events without sensitive secrets."""

    @staticmethod
    async def record(
        session: AsyncSession,
        event_type: str,
        resource: str,
        action: str,
        user_id: str | None = None,
        status: str = "success",
        details: dict | None = None,
    ) -> AuditLog:
        entry = AuditLog(
            user_id=user_id,
            event_type=event_type,
            resource=resource,
            action=action,
            status=status,
            correlation_id=correlation_id_ctx.get(),
            details=details or {},
        )
        session.add(entry)
        await session.commit()
        await session.refresh(entry)
        return entry
