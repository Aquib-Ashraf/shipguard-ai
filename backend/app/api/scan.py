from app.core.config import settings
from app.core.public_report import sanitize_public_report

import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Response,
)

from app.core.operation_lock import operation_lock
from app.core.scan_config import scan_settings

from app.schemas.scan import (
    ScanRequest,
    ScanResponse,
)

from app.services.scan.orchestrator import run_scan


logger = logging.getLogger(__name__)


router = APIRouter(
    tags=["Automated Scanning"],
)


ERROR_HTTP_STATUS = {
    "invalid_url": 400,
    "unauthorized_target": 403,
    "unauthorized_navigation": 403,

    "invalid_planning_context": 422,

    "discovery_busy": 429,
    "gemini_rate_limited": 429,

    "navigation_failed": 502,
    "browser_error": 502,
    "extraction_failed": 502,
    "discovery_failed": 502,
    "gemini_request_failed": 502,
    "gemini_invalid_response": 502,
    "ai_plan_validation_failed": 502,

    "gemini_not_configured": 503,
    "gemini_authentication_failed": 503,
    "gemini_unavailable": 503,

    "browser_timeout": 504,
    "gemini_timeout": 504,
    "scan_timeout": 504,

    "internal_error": 500,
    "execution_service_error": 500,
    "discovery_target_mismatch": 500,
    "execution_result_mismatch": 500,
}


@router.post(
    "/scan",
    response_model=ScanResponse,
    summary="Run an automated AI-powered website scan",
    description=(
        "Discover an authorized website, generate "
        "a validated AI test plan, execute the tests "
        "and return structured evidence."
    ),
    responses={
        400: {"model": ScanResponse},
        403: {"model": ScanResponse},
        429: {
            "description": (
                "Another operation is running or "
                "the AI provider usage limit was reached."
            )
        },
        500: {"model": ScanResponse},
        502: {"model": ScanResponse},
        503: {"model": ScanResponse},
        504: {"model": ScanResponse},
    },
)
async def scan(
    request: ScanRequest,
    response: Response,
) -> ScanResponse:

    response.headers["Cache-Control"] = "no-store"

    if operation_lock.locked():

        raise HTTPException(
            status_code=429,
            detail={
                "code": "scan_busy",
                "message": (
                    "Another website testing operation "
                    "is running. Please try again later."
                ),
            },
            headers={
                "Cache-Control": "no-store",
                "Retry-After": str(
                    scan_settings.scan_retry_after_seconds
                ),
            },
        )

    async with operation_lock:

        result = await run_scan(request)

    if result.status == "error":

        error_code = (
            result.error.code
            if result.error
            else "internal_error"
        )

        response.status_code = (
            ERROR_HTTP_STATUS.get(
                error_code,
                500,
            )
        )

        if response.status_code == 429:

            response.headers["Retry-After"] = str(
                scan_settings.scan_retry_after_seconds
            )

        logger.warning(
            "Scan unsuccessful: stage=%s code=%s",
            (
                result.error.stage
                if result.error
                else "unknown"
            ),
            error_code,
        )

    # Completed and partial scans return HTTP 200.
    # Individual assertion failures are not API errors.

    if settings.environment == "production":
        return ScanResponse.model_validate(
            sanitize_public_report(
                result.model_dump(mode="json")
            )
        )

    return result
