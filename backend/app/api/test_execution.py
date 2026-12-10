from app.core.operation_lock import operation_lock

import asyncio
import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Response,
)

from app.schemas.test_plan import (
    ExecuteTestsRequest,
)

from app.schemas.test_execution import (
    ExecuteTestsResponse,
)

from app.services.testing.executor import (
    execute_test_suite,
)

from app.services.testing.navigation import (
    validate_test_target,
)

from app.services.testing.errors import (
    InvalidTestError,
    TestingError,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Test Execution"],
)

execution_lock = operation_lock


@router.post(
    "/execute-tests",
    response_model=ExecuteTestsResponse,
    summary="Execute a deterministic browser test plan",
    responses={
        403: {
            "description": "Unauthorized website target"
        },
        422: {
            "description": "Invalid test plan"
        },
        429: {
            "description": "Test executor is busy"
        },
        500: {
            "description": "Internal execution error"
        },
    },
)
async def execute_tests(
    request: ExecuteTestsRequest,
    response: Response,
) -> ExecuteTestsResponse:

    response.headers["Cache-Control"] = "no-store"

    try:

        target_url = validate_test_target(
            request.url
        )

    except InvalidTestError:

        raise HTTPException(
            status_code=403,
            detail={
                "code": "unauthorized_target",
                "message": (
                    "The requested website is not "
                    "an authorized testing target."
                ),
            },
            headers={
                "Cache-Control": "no-store"
            },
        ) from None

    if execution_lock.locked():

        raise HTTPException(
            status_code=429,
            detail={
                "code": "executor_busy",
                "message": (
                    "Another test suite is currently "
                    "running. Please try again later."
                ),
            },
            headers={
                "Retry-After": "5",
                "Cache-Control": "no-store",
            },
        )

    async with execution_lock:

        try:

            return await execute_test_suite(
                target_url,
                request.plan,
            )

        except asyncio.CancelledError:
            raise

        except TestingError as exc:

            logger.warning(
                "Execution service rejected request: %s",
                exc.code,
            )

            raise HTTPException(
                status_code=500,
                detail={
                    "code": "execution_service_error",
                    "message": (
                        "The test execution service "
                        "could not complete the request."
                    ),
                },
                headers={
                    "Cache-Control": "no-store"
                },
            ) from None

        except Exception as exc:

            logger.error(
                "Unexpected execution API error: %s",
                type(exc).__name__,
            )

            raise HTTPException(
                status_code=500,
                detail={
                    "code": "internal_error",
                    "message": (
                        "An unexpected test execution "
                        "error occurred."
                    ),
                },
                headers={
                    "Cache-Control": "no-store"
                },
            ) from None
