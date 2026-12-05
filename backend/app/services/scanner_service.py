"""Scanner service managing profiles, saved scans, and CSV export."""

import csv
import io

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.pattern import SavedScanProfile
from app.scanner.engine import execute_scan
from app.scanner.profiles import DEFAULT_SCAN_PROFILES, ScanProfile
from app.schemas.scanner import SavedScanCreate, ScannerRunRequest, ScannerRunResponse


def list_scan_profiles() -> list[ScanProfile]:
    return list(DEFAULT_SCAN_PROFILES.values())


async def run_market_scan(db: AsyncSession, req: ScannerRunRequest) -> ScannerRunResponse:
    return await execute_scan(db, req)


async def save_scan_profile(
    db: AsyncSession, user_id: str, payload: SavedScanCreate
) -> SavedScanProfile:
    record = SavedScanProfile(
        user_id=user_id,
        name=payload.name,
        category=payload.category,
        filters=payload.filters.model_dump(),
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


async def list_saved_scans(db: AsyncSession, user_id: str) -> list[SavedScanProfile]:
    rows = (
        await db.execute(
            select(SavedScanProfile)
            .where(SavedScanProfile.user_id == user_id)
            .order_by(SavedScanProfile.created_at.desc())
        )
    ).scalars().all()
    return list(rows)


def export_scan_csv(scan_response: ScannerRunResponse) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Symbol",
            "Exchange",
            "Type",
            "Sector",
            "Price",
            "Change%",
            "Volume",
            "RelVolume",
            "Trend",
            "TechnicalScore",
            "Pattern",
            "ResearchScore",
            "RiskScore",
            "Trigger",
            "Timestamp",
        ]
    )
    for r in scan_response.results:
        writer.writerow(
            [
                r.canonical_symbol,
                r.exchange,
                r.instrument_type,
                r.sector,
                r.price,
                r.change_pct,
                r.volume,
                r.relative_volume,
                r.trend,
                r.technical_score,
                r.pattern,
                r.research_score,
                r.risk_score,
                r.trigger,
                r.timestamp.isoformat(),
            ]
        )
    return buf.getvalue()
