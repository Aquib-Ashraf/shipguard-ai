import logging
import time

from uuid import uuid4

from app.schemas.test_plan import TestPlan

from app.schemas.test_execution import (
    ExecuteTestsResponse,
)

from app.services.testing.executor import (
    execute_test_suite,
)

from app.services.testing.navigation import (
    validate_test_target,
)

from app.services.analysis.service import (
    failure_analyzer,
)

from app.services.persistence.repository import (
    scan_repository,
    calculate_plan_hash,
)

from app.services.regression.comparison import (
    compare_executions,
)


logger = logging.getLogger(__name__)


class RegressionError(Exception):

    def __init__(
        self,
        code: str,
        message: str,
        http_status: int = 400,
    ):
        super().__init__(message)

        self.code = code
        self.message = message
        self.http_status = http_status


async def run_regression(
    original_scan_id: str,
    url: str,
) -> dict:

    started = time.monotonic()

    target_url = validate_test_target(url)

    scan_repository.initialize()

    original = scan_repository.get(
        original_scan_id
    )

    if original is None:

        raise RegressionError(
            "scan_not_found",
            "The original scan was not found.",
            404,
        )

    if original["scan_type"] != "initial":

        raise RegressionError(
            "invalid_original_scan",
            "Select an original scan for regression testing.",
            400,
        )

    from app.services.targets.registry import JUDGEDESK_URL

    original_external = original["target_url"] == JUDGEDESK_URL
    destination_external = target_url == JUDGEDESK_URL

    if original_external or destination_external:
        if original["target_url"] != target_url:
            raise RegressionError(
                "incompatible_regression_target",
                "External regression requires the original authorized website.",
                400,
            )

    plan = TestPlan.model_validate_json(
        __import__("json").dumps(
            original["plan"]
        )
    )

    original_execution = (
        ExecuteTestsResponse.model_validate(
            original["execution"]
        )
    )

    plan_hash = calculate_plan_hash(plan)

    if plan_hash != original["plan_hash"]:

        raise RegressionError(
            "plan_integrity_error",
            "The stored test plan failed its integrity check.",
            409,
        )

    # Execute the exact original plan.
    # Do not invoke the AI test planner.

    execution = await execute_test_suite(
        target_url,
        plan,
    )

    if (
        execution.target_url != target_url
        or execution.plan_id != plan.plan_id
        or [
            item.test_id
            for item in execution.results
        ] != [
            item.test_id
            for item in plan.tests
        ]
    ):

        raise RegressionError(
            "execution_result_mismatch",
            "Regression results do not match the original plan.",
            500,
        )

    comparison = compare_executions(
        original_execution,
        execution,
    )

    analysis = await failure_analyzer.analyze(
        execution=execution,
        requirements=original["requirements"],
    )

    summary = execution.summary

    incomplete = (
        summary.invalid
        + summary.errors
        + summary.inconclusive
        + summary.skipped
    )

    duration_ms = int(
        (time.monotonic() - started) * 1000
    )

    report = {
        "scan_id": uuid4().hex,

        "scan_type": "regression",

        "parent_scan_id": original_scan_id,

        "status": (
            "partial"
            if incomplete or execution.error
            else "completed"
        ),

        "target_url": target_url,

        "original_target_url": original["target_url"],

        "plan_id": plan.plan_id,

        "plan_name": plan.name,

        "plan_hash": plan_hash,

        "plan_reused": True,

        "ai_model": original["ai_model"],

        "execution": execution.model_dump(
            mode="json"
        ),

        "analysis": analysis.model_dump(
            mode="json"
        ),

        "comparison": comparison.model_dump(
            mode="json"
        ),

        "duration_ms": duration_ms,

        "persisted": False,

        "created_at": None,

        "storage_warning": None,
    }

    try:

        metadata = scan_repository.save(
            scan_id=report["scan_id"],
            target_url=target_url,
            requirements=original["requirements"],
            ai_model=original["ai_model"],
            plan=plan,
            execution=execution,
            report=report,
            duration_ms=duration_ms,
            parent_scan_id=original_scan_id,
        )

        report["persisted"] = True

        report["created_at"] = metadata[
            "created_at"
        ]

    except Exception as exc:

        logger.warning(
            "Regression persistence failed: %s",
            type(exc).__name__,
        )

        report["storage_warning"] = (
            "Regression testing completed, but "
            "the report could not be saved."
        )

    return report
