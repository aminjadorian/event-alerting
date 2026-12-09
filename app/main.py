from fastapi import FastAPI

from app.api.auth import auth_router
from app.api.health import router
from app.api.user import user_router


def create_app() -> FastAPI:
    app = FastAPI(title="Event Alerting API", version="1.0.0")
    app.include_router(router=router, prefix="/api")
    app.include_router(router=auth_router, prefix="/api")
    app.include_router(router=user_router, prefix="/api")
    return app


app = create_app()
