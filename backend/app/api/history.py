from app.core.config import settings
from app.core.public_report import sanitize_public_report

import logging
import re

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
    Response,
)

from app.core.operation_lock import (
    operation_lock,
)

from app.core.scan_config import (
    scan_settings,
)

from app.schemas.regression import (
    RegressionRequest,
)

from app.services.persistence.repository import (
    scan_repository,
)

from app.services.regression.service import (
    run_regression,
    RegressionError,
)

from app.services.testing.errors import (
    InvalidTestError,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Scan History and Regression"],
)


def api_error(status, code, message):

    return HTTPException(
        status_code=status,
        detail={
            "code": code,
            "message": message,
        },
        headers={
            "Cache-Control": "no-store",
        },
    )


@router.get("/scans")
def list_scans(
    response: Response,
    limit: int = Query(
        default=30,
        ge=1,
        le=100,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
):

    response.headers["Cache-Control"] = "no-store"

    try:

        scan_repository.initialize()

        items = scan_repository.list_scans(
            limit=limit,
            offset=offset,
        )

        return {
            "items": items,
            "count": len(items),
            "limit": limit,
            "offset": offset,
        }

    except Exception as exc:

        logger.warning(
            "History retrieval failed: %s",
            type(exc).__name__,
        )

        raise api_error(
            503,
            "storage_unavailable",
            "Saved scan history is unavailable.",
        ) from None


@router.get("/scans/{scan_id}")
def get_scan(
    scan_id: str,
    response: Response,
):

    response.headers["Cache-Control"] = "no-store"

    if not re.fullmatch(
        r"[a-f0-9]{32}",
        scan_id,
    ):

        raise api_error(
            400,
            "invalid_scan_id",
            "The scan ID is invalid.",
        )

    try:

        scan_repository.initialize()

        record = scan_repository.get(scan_id)

    except Exception as exc:

        logger.warning(
            "Report retrieval failed: %s",
            type(exc).__name__,
        )

        raise api_error(
            503,
            "report_unavailable",
            "The saved report could not be retrieved.",
        ) from None

    if record is None:

        raise api_error(
            404,
            "scan_not_found",
            "The requested scan was not found.",
        )

    # Never expose the raw stored form-input values
    # through the history API.

    public_plan = record["plan"]

    for test in public_plan["tests"]:

        for step in test["steps"]:

            if step["action"] == "fill":
                step["value"] = "[REDACTED]"

            if step["action"] == "assert_value":
                step["expected"] = "[REDACTED]"

    report = record["report"]

    if settings.environment == "production":
        report = sanitize_public_report(report)
        public_plan = sanitize_public_report(public_plan)

    return {
        "scan_id": record["scan_id"],
        "scan_type": record["scan_type"],
        "parent_scan_id": record["parent_scan_id"],
        "target_url": record["target_url"],
        "created_at": record["created_at"],
        "ai_model": record["ai_model"],
        "plan_hash": record["plan_hash"],
        "plan": public_plan,
        "report": {
            **report,
            "persisted": True,
            "created_at": record["created_at"],
            "plan_hash": record["plan_hash"],
        },
    }


@router.post("/regression")
async def regression(
    request: RegressionRequest,
    response: Response,
):

    response.headers["Cache-Control"] = "no-store"

    if operation_lock.locked():

        raise HTTPException(
            status_code=429,
            detail={
                "code": "regression_busy",
                "message": (
                    "Another website testing operation "
                    "is currently running."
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

        try:

            result = await run_regression(
                original_scan_id=request.original_scan_id,
                url=request.url,
            )

            if settings.environment == "production":
                return sanitize_public_report(result)

            return result

        except RegressionError as exc:

            raise api_error(
                exc.http_status,
                exc.code,
                exc.message,
            ) from None

        except InvalidTestError as exc:

            raise api_error(
                403 if exc.code == "unauthorized_target"
                else 400,
                exc.code,
                "The regression target is invalid or unauthorized.",
            ) from None

        except Exception as exc:

            logger.warning(
                "Regression failed: %s",
                type(exc).__name__,
            )

            raise api_error(
                500,
                "regression_failed",
                "Regression testing could not be completed.",
            ) from None
