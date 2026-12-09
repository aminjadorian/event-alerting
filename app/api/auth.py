from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

import app.core.security
from app.core.config import settings
from app.db.session import get_session
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshTokenRequest, TokenResponse

auth_router = APIRouter(prefix="/auth", tags=["auth"])
DUMMY_HASH = app.core.security.hash_password("dummy-password-for-timing")


@auth_router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest, session: Annotated[AsyncSession, Depends(get_session)]
) -> TokenResponse:
    """
    Authenticate a user and return an access token.
    """

    email = body.email.lower()
    user = await session.scalar(select(User).where(User.email == email))

    hashed = user.hashed_password if user else DUMMY_HASH
    password_valid = app.core.security.verify_password(
        plain_password=body.password,
        hashed_password=hashed)

    if user is None or not password_valid or not user.is_active or user.is_deleted:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return await issue_tokens(session, user)

@auth_router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    body: RefreshTokenRequest,
    session: Annotated[AsyncSession, Depends(get_session)]
) -> TokenResponse:
    """
    Refresh an access token using a valid refresh token.
    """

    invalid = HTTPException(status_code=401, detail="Refresh token is not valid")
    now = datetime.now(UTC)

    hashed_refresh_token = app.core.security.hash_refresh_token(body.refresh_token)

    stored = await session.scalar(select(RefreshToken)
                                  .where(RefreshToken.token_hash == hashed_refresh_token)
                                  .with_for_update())

    if stored is None:
        raise invalid

    # Reuse detection: an already-rotated token was presented -> possibly stolen.
    # Revoke every active token of this user, save that, and reject the request.
    if stored.revoked_at is not None:
        await session.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == stored.user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=now)
        )
        await session.commit()
        raise invalid

    if stored.expires_at <= now:
        raise invalid

    user = await session.get(User, stored.user_id)
    if user is None or not user.is_active or user.is_deleted:
        raise invalid

    stored.revoked_at = now
    return await issue_tokens(session, user)

@auth_router.post("/logout", status_code=204)
async def logout(body: RefreshTokenRequest, 
                 session: Annotated[AsyncSession, Depends(get_session)]) -> None:

    hashed_refresh_token = app.core.security.hash_refresh_token(body.refresh_token)
    stored = await session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == hashed_refresh_token
        )
    )

    if stored is not None and stored.revoked_at is None:
        stored.revoked_at = datetime.now(UTC)
        await session.commit()
    
async def issue_tokens(session: AsyncSession, user: User) -> TokenResponse:
    raw_refresh_token = app.core.security.create_refresh_token()

    session.add(
        RefreshToken(
            user_id=user.id,
            token_hash=app.core.security.hash_refresh_token(raw_refresh_token),
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
        )
    )
    await session.commit()

    access_token = app.core.security.create_access_token(str(user.id), user.role.value)
    return TokenResponse(access_token=access_token, refresh_token=raw_refresh_token)