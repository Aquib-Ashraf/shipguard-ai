import asyncio
import logging
import time

from dataclasses import asdict
from uuid import uuid4

from app.core.scan_config import scan_settings

from app.schemas.scan import (
    SCAN_STAGE_ORDER,
    ScanRequest,
    ScanResponse,
    ScanError,
    ScanStageResult,
    ScanPlanningResult,
    ScanTokenUsage,
)

from app.services.discovery.service import (
    discover_website,
)

from app.services.ai.planner import (
    ai_planner,
)

from app.services.ai.errors import (
    AIPlanningError,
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


def elapsed_ms(started: float) -> int:

    return max(
        0,
        int(
            (time.monotonic() - started) * 1000
        ),
    )


async def run_core_scan(
    request: ScanRequest,
    *,
    capture_plan=None,
) -> ScanResponse:

    started = time.monotonic()

    scan_id = uuid4().hex

    target_url = ""

    discovery = None
    planning = None
    execution = None

    stages = {}

    current_stage = "validation"

    stage_started = time.monotonic()

    def begin_stage(name):

        nonlocal current_stage
        nonlocal stage_started

        current_stage = name
        stage_started = time.monotonic()

    def complete_stage():

        stages[current_stage] = ScanStageResult(
            stage=current_stage,
            status="completed",
            duration_ms=elapsed_ms(
                stage_started
            ),
        )

    def build_response(
        status,
        error=None,
    ):

        ordered_stages = [
            stages.get(name)
            or ScanStageResult(
                stage=name,
                status="skipped",
                duration_ms=0,
            )
            for name in SCAN_STAGE_ORDER
        ]

        return ScanResponse(
            scan_id=scan_id,
            status=status,
            target_url=target_url,
            discovery=discovery,
            planning=planning,
            execution=execution,
            stages=ordered_stages,
            duration_ms=elapsed_ms(started),
            error=error,
        )

    def fail(
        code,
        message,
        *,
        partial=False,
    ):

        error = ScanError(
            stage=current_stage,
            code=code,
            message=message,
        )

        stages[current_stage] = ScanStageResult(
            stage=current_stage,
            status=(
                "partial"
                if partial
                else "error"
            ),
            duration_ms=elapsed_ms(
                stage_started
            ),
            error=error,
        )

        return build_response(
            "partial" if partial else "error",
            error,
        )

    try:

        async with asyncio.timeout(
            scan_settings.scan_timeout_ms / 1000
        ):

            # Stage 1: Validate the target.

            begin_stage("validation")

            try:

                target_url = validate_test_target(
                    request.url
                )

            except InvalidTestError as exc:

                return fail(
                    exc.code,
                    "The website URL is invalid "
                    "or is not an authorized target.",
                )

            complete_stage()

            # Stage 2: Discover the website.

            begin_stage("discovery")

            discovery = await discover_website(
                target_url
            )

            if discovery.status != "success":

                return fail(
                    (
                        discovery.error.code
                        if discovery.error
                        else "discovery_failed"
                    ),
                    (
                        discovery.error.message
                        if discovery.error
                        else "Website discovery failed."
                    ),
                )

            if discovery.target_url != target_url:

                discovery = None

                return fail(
                    "discovery_target_mismatch",
                    "Discovery returned an unexpected target.",
                )

            complete_stage()

            # Stage 3: Generate a validated AI plan.

            begin_stage("planning")

            from app.core.config import settings
            from app.core.public_scan_policy import (
                get_public_requirements,
            )
            from app.services.ai.fallback import (
                FALLBACK_ERROR_CODES,
                build_fallback_plan,
            )
            from app.services.ai.planner import PlanningResult
            from app.services.ai.gemini_client import TokenUsage

            planning_source = "ai_generated"
            fallback_reason = None
            planning_started = time.monotonic()

            try:
                generated = await ai_planner.generate_plan(
                    target_url=target_url,
                    discovery=discovery,
                    expected_functionality=request.requirements,
                )

            except AIPlanningError as exc:

                fallback_allowed = (
                    settings.environment == "production"
                    and exc.code in FALLBACK_ERROR_CODES
                    and request.requirements
                    == get_public_requirements(target_url)
                )

                if not fallback_allowed:
                    raise

                plan = build_fallback_plan(target_url)

                planning_source = "deterministic_fallback"
                fallback_reason = exc.code

                logger.warning(
                    "Using deterministic fallback: %s",
                    exc.code,
                )

                generated = PlanningResult(
                    plan=plan,
                    model="deterministic-fallback",
                    attempts=1,
                    duration_ms=elapsed_ms(planning_started),
                    token_usage=TokenUsage(),
                )

            if capture_plan is not None:
                capture_plan(generated.plan)

            planning = ScanPlanningResult(
                source=planning_source,
                fallback_reason=fallback_reason,
                plan_id=generated.plan.plan_id,
                plan_name=generated.plan.name,
                model=generated.model,
                attempts=generated.attempts,
                generated_test_count=(
                    generated.generated_test_count
                ),
                duration_ms=generated.duration_ms,
                token_usage=ScanTokenUsage(
                    **asdict(generated.token_usage)
                ),
            )

            complete_stage()

            # Stage 4: Execute the validated plan.

            begin_stage("execution")

            execution = await execute_test_suite(
                target_url,
                generated.plan,
            )

            expected_ids = [
                test.test_id
                for test in generated.plan.tests
            ]

            actual_ids = [
                test.test_id
                for test in execution.results
            ]

            if (
                execution.target_url != target_url
                or execution.plan_id != planning.plan_id
                or execution.summary.total
                != planning.generated_test_count
                or actual_ids != expected_ids
            ):

                execution = None

                return fail(
                    "execution_result_mismatch",
                    "Execution results did not match "
                    "the generated test plan.",
                )

            summary = execution.summary

            incomplete = (
                summary.invalid
                + summary.errors
                + summary.inconclusive
                + summary.skipped
            )

            if execution.error is not None:

                return fail(
                    execution.error.code,
                    execution.error.message,
                    partial=True,
                )

            if incomplete:

                return fail(
                    "incomplete_test_execution",
                    "One or more tests could not "
                    "be reliably completed.",
                    partial=True,
                )

            # Assertion failures are valid test
            # outcomes, not workflow failures.

            complete_stage()

            return build_response("completed")

    except asyncio.CancelledError:

        raise

    except TimeoutError:

        return fail(
            "scan_timeout",
            "The scan exceeded its overall deadline.",
        )

    except AIPlanningError as exc:

        return fail(
            exc.code,
            exc.message,
        )

    except TestingError as exc:

        logger.warning(
            "Scan execution service error: %s",
            exc.code,
        )

        return fail(
            "execution_service_error",
            "The test execution service "
            "could not complete the scan.",
        )

    except Exception as exc:

        logger.error(
            "Scan failed at stage=%s type=%s",
            current_stage,
            type(exc).__name__,
        )

        return fail(
            "internal_error",
            "An unexpected scan error occurred.",
        )



async def run_scan(
    request: ScanRequest,
) -> ScanResponse:

    from app.services.analysis.service import (
        failure_analyzer,
    )

    from app.services.persistence.repository import (
        scan_repository,
    )

    started = time.monotonic()

    from app.core.config import settings
    from app.core.public_scan_policy import get_public_requirements

    if settings.environment == "production":
        request = request.model_copy(
            update={
                "requirements": get_public_requirements(
                    request.url
                )
            }
        )

    captured_plans = []

    result = await run_core_scan(
        request,
        capture_plan=captured_plans.append,
    )

    if result.execution is None:
        return result

    analysis = await failure_analyzer.analyze(
        execution=result.execution,
        discovery=result.discovery,
        requirements=request.requirements,
    )

    result = ScanResponse.model_validate({
        **result.model_dump(),
        "analysis": analysis.model_dump(),
        "duration_ms": elapsed_ms(started),
    })

    try:
        if len(captured_plans) != 1:
            raise ValueError("Missing validated plan")

        plan = captured_plans[0]

        # Persistence is restricted to synthetic demo inputs.
        allowed_inputs = {
            "",
            "demo@example.com",
            "Demo123!",
            "wrongpassword",
            "wrong-password",
            "WrongPassword",
            "WrongPassword123!",
            "invalid",
            "invalid-email",
            "invalid@example.com",
            "wrong@example.com",
            "headphones",
            "wireless mouse",
            "keyboard",
            "smartwatch",
            "nonexistent",
            "nonexistentproduct",
        }

        from app.services.targets.registry import get_target_profile
        from app.services.targets.execution_policy import (
            SYNTHETIC_INPUTS,
            validate_external_step,
        )

        profile = get_target_profile(result.target_url)

        if profile is not None and profile.external:
            allowed_inputs = set(SYNTHETIC_INPUTS)

            for test in plan.tests:
                for step in test.steps:
                    validate_external_step(result.target_url, step)

        for test in plan.tests:
            for step in test.steps:
                if step.action == "fill":
                    if (
                        step.value not in allowed_inputs
                        and step.value.lower()
                        not in allowed_inputs
                    ):
                        raise ValueError(
                            "Non-allowlisted demo input"
                        )

        scan_repository.initialize()

        metadata = scan_repository.save(
            scan_id=result.scan_id,
            target_url=result.target_url,
            requirements=request.requirements,
            ai_model=result.planning.model,
            plan=plan,
            execution=result.execution,
            report=result.model_dump(mode="json"),
            duration_ms=result.duration_ms,
        )

        return ScanResponse.model_validate({
            **result.model_dump(),
            "persisted": True,
            "created_at": metadata["created_at"],
            "plan_hash": metadata["plan_hash"],
        })

    except Exception as exc:

        safe_reasons = {
            "Missing validated plan": "missing_plan",
            "Non-allowlisted demo input": "unsafe_demo_input",
            "Report contains detectable sensitive data.": "sensitive_data",
            "Plan ID mismatch.": "plan_id_mismatch",
            "Target URL mismatch.": "target_mismatch",
            "Execution test IDs mismatch.": "test_id_mismatch",
            "Scan exceeds the storage size limit.": "report_too_large",
            "The scan storage limit has been reached.": "storage_full",
        }

        reason = safe_reasons.get(
            str(exc),
            "unexpected_storage_error",
        )

        logger.warning(
            "Scan persistence failed: %s (%s)",
            reason,
            type(exc).__name__,
        )

        return ScanResponse.model_validate({
            **result.model_dump(),
            "persisted": False,
            "storage_warning": (
                "The scan completed, but its report "
                "could not be saved safely."
            ),
        })
