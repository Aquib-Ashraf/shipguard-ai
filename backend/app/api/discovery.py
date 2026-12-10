from app.core.operation_lock import operation_lock

from fastapi import (
    APIRouter,
    Response,
)

from app.schemas.discovery import (
    DiscoveryRequest,
    DiscoveryResponse,
)

from app.services.discovery.service import (
    discover_website,
    error_response,
)


router = APIRouter(
    tags=["Website Discovery"]
)

discovery_lock = operation_lock


ERROR_HTTP_STATUS = {
    "invalid_url": 400,
    "unauthorized_target": 403,
    "unauthorized_navigation": 403,
    "navigation_failed": 502,
    "browser_timeout": 504,
    "browser_error": 502,
    "extraction_failed": 502,
    "discovery_busy": 429,
    "internal_error": 500,
}


@router.post(
    "/discover",
    response_model=DiscoveryResponse,
    responses={
        400: {"model": DiscoveryResponse},
        403: {"model": DiscoveryResponse},
        429: {"model": DiscoveryResponse},
        500: {"model": DiscoveryResponse},
        502: {"model": DiscoveryResponse},
        504: {"model": DiscoveryResponse},
    },
)
async def discover(
    request: DiscoveryRequest,
    response: Response,
) -> DiscoveryResponse:
    response.headers["Cache-Control"] = "no-store"

    if discovery_lock.locked():
        response.status_code = 429

        response.headers["Retry-After"] = "5"

        return error_response(
            "discovery_busy"
        )

    async with discovery_lock:
        result = await discover_website(
            request.url
        )

    if result.error is not None:
        response.status_code = (
            ERROR_HTTP_STATUS.get(
                result.error.code,
                500,
            )
        )

    return result


from fastapi import Request
from fastapi.exception_handlers import (
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


async def discovery_validation_handler(
    request: Request,
    exc: RequestValidationError,
):
    if (
        request.method == "POST"
        and request.url.path == "/api/discover"
    ):
        return JSONResponse(
            status_code=422,
            content=error_response(
                "invalid_url"
            ).model_dump(mode="json"),
            headers={
                "Cache-Control": "no-store",
            },
        )

    if (
        request.method == "POST"
        and request.url.path == "/api/regression"
    ):
        return JSONResponse(
            status_code=422,
            content={
                "detail": {
                    "code": "invalid_regression_request",
                    "message": (
                        "Provide a valid original scan ID "
                        "and an authorized target URL."
                    ),
                },
            },
            headers={
                "Cache-Control": "no-store",
            },
        )

    if (
        request.method == "POST"
        and request.url.path == "/api/scan"
    ):
        return JSONResponse(
            status_code=422,
            content={
                "detail": {
                    "code": "invalid_scan_request",
                    "message": (
                        "Provide a valid website URL "
                        "and optional requirements "
                        "of at most 4000 characters."
                    ),
                },
            },
            headers={
                "Cache-Control": "no-store",
            },
        )

    return await request_validation_exception_handler(
        request,
        exc,
    )

