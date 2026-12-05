from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_session
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse

auth_router = APIRouter(prefix="/auth", tags=["auth"])
DUMMY_HASH = hash_password("dummy-password-for-timing")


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
    password_valid = verify_password(plain_password=body.password, hashed_password=hashed)

    if user is None or not password_valid:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return TokenResponse(access_token=create_access_token(str(user.id), user.role.value))
