"""Agent research memory service."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.research_report import ResearchReportRecord


async def fetch_prior_research_memory(
    db: AsyncSession, user_id: str, canonical_symbol: str, limit: int = 3
) -> list[dict]:
    rows = (
        await db.execute(
            select(ResearchReportRecord)
            .where(
                ResearchReportRecord.user_id == user_id,
                ResearchReportRecord.canonical_symbol == canonical_symbol.upper(),
            )
            .order_by(ResearchReportRecord.created_at.desc())
            .limit(limit)
        )
    ).scalars().all()
    return [
        {
            "report_id": r.id,
            "created_at": r.created_at.isoformat(),
            "research_score": r.research_score,
            "risk_score": r.risk_score,
        }
        for r in rows
    ]
