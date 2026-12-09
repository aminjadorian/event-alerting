from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse

user_router = APIRouter(prefix="/user", tags=["user"])


@user_router.get("/me", response_model=UserResponse)
async def read_me(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    return UserResponse(
        id=user.id,
        name=user.name,
        role=user.role.value,
        email=user.email,
        created_at=user.created_at,
    )
