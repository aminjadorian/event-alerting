

import uuid
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.user import User, UserRole

bearer = HTTPBearer(auto_error=False)

async def get_current_user(
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
        session: Annotated[AsyncSession, Depends(get_session)],
) -> User:
    unauthorized = HTTPException(401, "Not authenticated", {"WWW-Authenticate": "Bearer"})

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(str(payload["sub"]))

    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized from None

    user = await session.get(User, user_id)

    if user is None or not user.is_active or user.is_deleted:
        raise unauthorized

    return user

async def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(403, "Admin privileges required")

    return user