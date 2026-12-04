
from fastapi import FastAPI
from app.api.health import router

def create_app():
    app = FastAPI(title="Event Alerting API", version="1.0.0")
    app.include_router(router= router, prefix="/api")
    return app

app = create_app()