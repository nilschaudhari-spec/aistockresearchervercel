"""User management endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserOut, UserPreferencesUpdate, UserRoleUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me/preferences", response_model=UserOut)
async def get_my_preferences(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me/preferences", response_model=UserOut)
async def update_my_preferences(
    payload: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    merged = {**(current_user.preferences or {}), **payload.preferences}
    current_user.preferences = merged
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.get("", response_model=list[UserOut])
async def list_users(
    _: User = Depends(require_permission("*")),
    db: AsyncSession = Depends(get_db),
) -> list[User]:
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    return list(result.scalars().all())


@router.patch("/{user_id}/role", response_model=UserOut)
async def update_user_role(
    user_id: str,
    payload: UserRoleUpdate,
    _: User = Depends(require_permission("*")),
    db: AsyncSession = Depends(get_db),
) -> User:
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None:
        raise NotFoundError("User not found")
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    return user
