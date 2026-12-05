"""Authentication API endpoints: register, login, refresh, logout, me."""

from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.audit.audit_service import AuditService
from app.audit.events import AUTH_LOGIN_FAILURE, AUTH_LOGIN_SUCCESS, AUTH_REGISTER
from app.core.config import get_settings
from app.core.exceptions import AppError, AuthenticationError
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.database.session import get_db
from app.models.user import RefreshToken, User
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> User:
    existing = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing.scalar_one_or_none() is not None:
        raise AppError("Email is already registered", status.HTTP_409_CONFLICT, "email_exists")

    # First registered user is promoted to admin for initial bootstrap convenience;
    # subsequent registrations default to researcher.
    any_user = (await db.execute(select(User.id).limit(1))).scalar_one_or_none()
    role = "admin" if any_user is None else "researcher"

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role=role,
        preferences={"default_exchange": "NSE", "default_timeframe": "1D"},
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    await AuditService.record(
        db, AUTH_REGISTER, "user", "register", user_id=user.id, details={"role": role}
    )
    return user


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    settings = get_settings()
    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.hashed_password):
        await AuditService.record(
            db,
            AUTH_LOGIN_FAILURE,
            "auth",
            "login",
            status="failure",
            details={"email": payload.email.lower()},
        )
        raise AuthenticationError("Invalid email or password")

    if not user.is_active:
        raise AuthenticationError("Account is disabled")

    access_token = create_token(user.id, user.role, token_type="access")
    refresh_token = create_token(user.id, user.role, token_type="refresh")
    decoded = decode_token(refresh_token, expected_type="refresh")

    db.add(
        RefreshToken(
            user_id=user.id,
            token_jti=decoded["jti"],
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.refresh_token_expire_days),
        )
    )
    await db.commit()
    await AuditService.record(db, AUTH_LOGIN_SUCCESS, "auth", "login", user_id=user.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in_minutes=settings.access_token_expire_minutes,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    settings = get_settings()
    try:
        decoded = decode_token(payload.refresh_token, expected_type="refresh")
    except jwt.PyJWTError as exc:
        raise AuthenticationError(f"Invalid refresh token: {exc}") from exc

    jti = decoded.get("jti")
    user_id = decoded.get("sub")
    token_row = (
        await db.execute(select(RefreshToken).where(RefreshToken.token_jti == jti))
    ).scalar_one_or_none()
    if token_row is None or token_row.revoked:
        raise AuthenticationError("Refresh token revoked or unknown")

    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if user is None or not user.is_active:
        raise AuthenticationError("User not found or inactive")

    token_row.revoked = True
    new_access = create_token(user.id, user.role, token_type="access")
    new_refresh = create_token(user.id, user.role, token_type="refresh")
    new_decoded = decode_token(new_refresh, expected_type="refresh")
    db.add(
        RefreshToken(
            user_id=user.id,
            token_jti=new_decoded["jti"],
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=settings.refresh_token_expire_days),
        )
    )
    await db.commit()

    return TokenResponse(
        access_token=new_access,
        refresh_token=new_refresh,
        expires_in_minutes=settings.access_token_expire_minutes,
    )


@router.post("/logout")
async def logout(
    payload: RefreshRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    try:
        decoded = decode_token(payload.refresh_token, expected_type="refresh")
        token_row = (
            await db.execute(
                select(RefreshToken).where(
                    RefreshToken.token_jti == decoded.get("jti"),
                    RefreshToken.user_id == current_user.id,
                )
            )
        ).scalar_one_or_none()
        if token_row:
            token_row.revoked = True
            await db.commit()
    except jwt.PyJWTError:
        pass
    return {"status": "logged_out"}


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
