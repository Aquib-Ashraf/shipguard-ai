from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.browser_check import (
    router as browser_check_router,
)
from app.core.browser_config import SCREENSHOT_DIR

from app.api.health import router as health_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-powered automated website testing "
        "and debugging agent."
    ),
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Accept", "Content-Type"],
)


app.include_router(health_router, prefix="/api")

app.include_router(
    browser_check_router,
    prefix="/api",
)

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

app.mount(
    "/artifacts/screenshots",
    StaticFiles(
        directory=str(SCREENSHOT_DIR),
        html=False,
        follow_symlink=False,
    ),
    name="screenshots",
)
