from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["Health Check"])


class HealthCheckResponse(BaseModel):
    status: str


@router.get("/health", response_model=HealthCheckResponse)
async def health_check() -> HealthCheckResponse:
    return HealthCheckResponse(status="Ok")
