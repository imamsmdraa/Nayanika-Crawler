from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from api.routes.health import router as health_router
from api.routes.dashboard import router as dashboard_router
from api.routes.urls import router as urls_router
from api.routes.batches import router as batches_router
from api.routes.verification import router as verification_router
from config import get_settings
from pathlib import Path


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(health_router)
app.include_router(dashboard_router)
app.include_router(urls_router)
app.include_router(batches_router)
app.include_router(verification_router)

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
