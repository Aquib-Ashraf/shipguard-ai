from app.api.history import router as history_router
from app.api.reports import router as reports_router
from app.api.dev_testing import router as dev_testing_router
from app.api.test_execution import router as test_execution_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.demo import router as demo_router
from app.api.browser_check import (
    router as browser_check_router,
)
from app.core.browser_config import SCREENSHOT_DIR

from app.api.health import router as health_router
from app.core.config import settings

from fastapi.exceptions import RequestValidationError

from app.api.discovery import (
    router as discovery_router,
    discovery_validation_handler,
)

from app.api.scan import router as scan_router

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
    allow_methods=["GET", "POST"],
    allow_headers=["Accept", "Content-Type"],
)


app.include_router(health_router, prefix="/api")

app.include_router(
    browser_check_router,
    prefix="/api",
)
app.include_router(demo_router, prefix="/api")

app.include_router(
    discovery_router,
    prefix="/api",
)

app.add_exception_handler(
    RequestValidationError,
    discovery_validation_handler,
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


app.include_router(
    test_execution_router,
    prefix="/api",
)


app.include_router(
    dev_testing_router,
    prefix="/api",
)

app.include_router(
    scan_router,
    prefix="/api",
)


app.include_router(history_router, prefix="/api")


# Production frontend integration
if settings.environment == "production":
    from app.core.frontend import mount_frontend

    mount_frontend(app)


# Production deployment security
if settings.environment == "production":
    from app.core.deployment_security import (
        configure_deployment_security,
    )

    configure_deployment_security(app)
