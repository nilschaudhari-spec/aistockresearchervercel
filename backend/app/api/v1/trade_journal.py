"""Trade Journal API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.journal.trade_journal import create_journal_entry, get_journal_summary
from app.models.user import User
from app.schemas.paper_trading import JournalEntryCreate, JournalEntryOut

router = APIRouter(prefix="/trade-journal", tags=["Trade Journal"])


@router.post("", response_model=JournalEntryOut, status_code=status.HTTP_201_CREATED)
async def add_journal_entry(
    payload: JournalEntryCreate,
    current_user: User = Depends(require_permission("journal:write")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_journal_entry(
        db,
        user_id=current_user.id,
        canonical_symbol=payload.canonical_symbol,
        side=payload.side,
        entry_price=payload.entry_price,
        exit_price=payload.exit_price,
        quantity=payload.quantity,
        setup_tag=payload.setup_tag,
        emotion_tag=payload.emotion_tag,
        notes=payload.notes,
    )


@router.get("")
async def list_journal_and_analytics(
    current_user: User = Depends(require_permission("journal:write")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    summary = await get_journal_summary(db, current_user.id)
    summary["entries"] = [JournalEntryOut.model_validate(e) for e in summary["entries"]]
    return summary
