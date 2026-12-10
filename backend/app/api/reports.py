import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
    Response,
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from app.core.operation_lock import operation_lock

from app.services.persistence.repository import (
    scan_repository,
)

from app.services.regression.service import (
    run_regression,
)

from app.services.testing.errors import (
    InvalidTestError,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Reports and Regression"]
)


class RegressionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    original_scan_id: str = Field(
        pattern=r"^[a-f0-9]{32}$"
    )

    target_url: str = Field(
        min_length=1,
        max_length=2048,
    )


def public_report(record):

    # Do not expose raw executable input values.
    plan = record["plan"]

    for test in plan["tests"]:
        for step in test["steps"]:

            if step["action"] == "fill":
                step["value"] = "[REDACTED]"

            if step["action"] == "assert_value":
                step["expected"] = "[REDACTED]"

    report = record["report"]

    return {
        **report,
        "scan_id": record["scan_id"],
        "created_at": record["created_at"],
        "scan_type": record["scan_type"],
        "parent_scan_id": record["parent_scan_id"],
        "plan_hash": record["plan_hash"],
        "ai_model": record["ai_model"],
        "plan": plan,
        "persisted": True,
    }


@router.get("/scans")
def list_scans(
    response: Response,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):

    response.headers["Cache-Control"] = "no-store"

    try:
        scan_repository.initialize()

        return {
            "scans": scan_repository.list_scans(
                limit=limit,
                offset=offset,
            )
        }

    except Exception as exc:

        logger.warning(
            "History retrieval failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Scan history is unavailable.",
        ) from None


@router.get("/scans/{scan_id}")
def get_scan(
    scan_id: str,
    response: Response,
):

    response.headers["Cache-Control"] = "no-store"

    try:
        scan_repository.initialize()

        record = scan_repository.get(scan_id)

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Saved report is unavailable.",
        ) from None

    if record is None:

        raise HTTPException(
            status_code=404,
            detail="Scan not found.",
        )

    return public_report(record)


@router.post("/regression")
async def regression(
    request: RegressionRequest,
    response: Response,
):

    response.headers["Cache-Control"] = "no-store"

    if operation_lock.locked():

        raise HTTPException(
            status_code=429,
            detail="Another testing operation is running.",
            headers={"Retry-After": "5"},
        )

    async with operation_lock:

        try:
            return await run_regression(
                request.original_scan_id,
                request.target_url,
            )

        except InvalidTestError:

            raise HTTPException(
                status_code=403,
                detail="Unauthorized testing target.",
            ) from None

        except LookupError:

            raise HTTPException(
                status_code=404,
                detail="Original scan not found.",
            ) from None

        except Exception as exc:

            logger.warning(
                "Regression failed: %s",
                type(exc).__name__,
            )

            raise HTTPException(
                status_code=500,
                detail="Regression could not be completed.",
            ) from None
