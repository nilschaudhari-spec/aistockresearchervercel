"""Market Scanner API routes."""

from fastapi import APIRouter, Depends, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.database.session import get_db
from app.models.user import User
from app.scanner.profiles import ScanProfile
from app.schemas.scanner import (
    SavedScanCreate,
    SavedScanOut,
    ScannerRunRequest,
    ScannerRunResponse,
)
from app.services.scanner_service import (
    export_scan_csv,
    list_saved_scans,
    list_scan_profiles,
    run_market_scan,
    save_scan_profile,
)

router = APIRouter(prefix="/scanner", tags=["Scanner"])


@router.get("/profiles", response_model=list[ScanProfile])
async def get_profiles(_: User = Depends(get_current_user)) -> list[ScanProfile]:
    return list_scan_profiles()


@router.post("/run", response_model=ScannerRunResponse)
async def run_scanner(
    payload: ScannerRunRequest,
    _: User = Depends(require_permission("scanner:read")),
    db: AsyncSession = Depends(get_db),
) -> ScannerRunResponse:
    return await run_market_scan(db, payload)


@router.post("/export/csv", response_class=PlainTextResponse)
async def export_scanner_csv(
    payload: ScannerRunRequest,
    _: User = Depends(require_permission("scanner:read")),
    db: AsyncSession = Depends(get_db),
) -> PlainTextResponse:
    res = await run_market_scan(db, payload)
    csv_text = export_scan_csv(res)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=scanner_results.csv"},
    )


@router.post("/saved", response_model=SavedScanOut, status_code=status.HTTP_201_CREATED)
async def create_saved_scan(
    payload: SavedScanCreate,
    current_user: User = Depends(require_permission("scanner:write")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await save_scan_profile(db, current_user.id, payload)


@router.get("/saved", response_model=list[SavedScanOut])
async def get_saved_scans(
    current_user: User = Depends(require_permission("scanner:read")),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_saved_scans(db, current_user.id)
