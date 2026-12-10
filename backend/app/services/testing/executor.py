import asyncio
import logging
import time

from uuid import uuid4

from app.core.testing_config import testing_config

from app.schemas.test_plan import (
    ActionType,
    TestCase,
    TestPlan,
)

from app.schemas.test_execution import (
    ExecutionError,
    ExecutionStatus,
    StepExecutionResult,
    FailureEvidence,
    TestExecutionResult,
    TestSuiteSummary,
    ExecuteTestsResponse,
)

from app.services.discovery.sanitizer import (
    sanitize_text,
)

from app.services.testing.actions import (
    execute_step,
    expected_for_step,
)

from app.services.testing.browser_session import (
    suite_browser,
    test_browser_session,
)

from app.services.testing.navigation import (
    navigate,
    validate_test_target,
)

from app.services.testing.evidence import (
    capture_failure_screenshot,
    collect_browser_evidence,
)

from app.services.testing.errors import TestingError


logger = logging.getLogger(__name__)


def elapsed_ms(started: float) -> int:
    return int(
        (time.monotonic() - started) * 1000
    )


def make_error(
    code: str,
    message: str,
) -> ExecutionError:

    return ExecutionError(
        code=code,
        message=message,
    )


def safe_value(value):

    if isinstance(value, str):
        return sanitize_text(
            value,
            maximum=2000,
        )

    return value


def skipped_step(
    step,
    reason: ExecutionError,
) -> StepExecutionResult:

    return StepExecutionResult(
        step_id=step.step_id,
        action=ActionType(step.action),
        description=step.description,
        selector=getattr(
            step,
            "selector",
            None,
        ),
        status=ExecutionStatus.SKIPPED,
        expected=safe_value(
            expected_for_step(step)
        ),
        actual=None,
        duration_ms=0,
        error=reason,
    )


def complete_skipped_steps(
    test: TestCase,
    results: list[StepExecutionResult],
):

    reason = make_error(
        "prerequisite_failed",
        "An earlier operation prevented this step from running.",
    )

    completed_ids = {
        result.step_id
        for result in results
    }

    for step in test.steps:

        if step.step_id not in completed_ids:

            results.append(
                skipped_step(
                    step,
                    reason,
                )
            )


def make_test_result(
    test: TestCase,
    status: ExecutionStatus,
    steps: list[StepExecutionResult],
    started: float,
    *,
    reason: ExecutionError | None = None,
    failed_step: StepExecutionResult | None = None,
    screenshot_url: str | None = None,
    evidence: dict | None = None,
) -> TestExecutionResult:

    evidence = evidence or {}

    duration = elapsed_ms(started)

    page_url = evidence.get("page_url")

    javascript_errors = evidence.get(
        "javascript_errors",
        [],
    )[:30]

    network_errors = evidence.get(
        "failed_network_requests",
        [],
    )[:30]

    failure = None

    if status != ExecutionStatus.PASSED:

        if reason is None:

            reason = make_error(
                "execution_unsuccessful",
                "The test could not complete successfully.",
            )

        failure = FailureEvidence(
            test_id=test.test_id,
            test_name=test.name,

            failed_step_id=(
                failed_step.step_id
                if failed_step
                else None
            ),

            failed_action=(
                failed_step.action
                if failed_step
                else None
            ),

            selector=(
                failed_step.selector
                if failed_step
                else None
            ),

            expected=(
                failed_step.expected
                if failed_step
                else None
            ),

            actual=(
                failed_step.actual
                if failed_step
                else None
            ),

            page_url=page_url,
            screenshot_url=screenshot_url,
            javascript_errors=javascript_errors,
            network_errors=network_errors,
            duration_ms=duration,
            reason=reason,
        )

    return TestExecutionResult(
        test_id=test.test_id,
        name=test.name,
        description=test.description,
        expected_behavior=test.expected_behavior,
        status=status,
        steps=steps,
        duration_ms=duration,
        final_url=page_url,
        javascript_errors=javascript_errors,
        network_errors=network_errors,
        failure=failure,
    )


def unexecuted_test(
    test: TestCase,
    status: ExecutionStatus,
    reason: ExecutionError,
) -> TestExecutionResult:

    started = time.monotonic()

    steps = [
        skipped_step(
            step,
            reason,
        )
        for step in test.steps
    ]

    return make_test_result(
        test,
        status,
        steps,
        started,
        reason=reason,
    )


async def execute_test_case(
    browser,
    target_url: str,
    test: TestCase,
) -> TestExecutionResult:

    started = time.monotonic()

    steps = []

    status = ExecutionStatus.PASSED

    reason = None
    failed_step = None
    screenshot_url = None
    evidence = {}

    active_step = None

    try:

        async with test_browser_session(
            browser,
            target_url,
        ) as session:

            try:

                async with asyncio.timeout(
                    testing_config.test_timeout_ms / 1000
                ):

                    # Every test starts at the same
                    # authorized storefront.
                    await navigate(
                        session.page,
                        target_url,
                        ".",
                        session.evidence,
                        session.navigation,
                    )

                    for step in test.steps:

                        active_step = step

                        result = await execute_step(
                            session,
                            step,
                        )

                        result = result.model_copy(
                            update={
                                "expected": safe_value(
                                    result.expected
                                ),
                                "actual": safe_value(
                                    result.actual
                                ),
                            }
                        )

                        steps.append(result)

                        active_step = None

                        if (
                            result.status
                            != ExecutionStatus.PASSED
                        ):

                            status = result.status
                            reason = result.error
                            failed_step = result

                            break

            except TimeoutError:

                status = ExecutionStatus.ERROR

                reason = make_error(
                    "test_timeout",
                    "The test exceeded its execution deadline.",
                )

                if active_step is not None:

                    failed_step = StepExecutionResult(
                        step_id=active_step.step_id,
                        action=ActionType(
                            active_step.action
                        ),
                        description=active_step.description,
                        selector=getattr(
                            active_step,
                            "selector",
                            None,
                        ),
                        status=status,
                        expected=safe_value(
                            expected_for_step(active_step)
                        ),
                        actual=None,
                        duration_ms=elapsed_ms(started),
                        error=reason,
                    )

                    steps.append(failed_step)

            except TestingError as exc:

                status = exc.status

                reason = make_error(
                    exc.code,
                    exc.message,
                )

            except Exception as exc:

                logger.warning(
                    "Test execution failed: %s",
                    type(exc).__name__,
                )

                status = ExecutionStatus.ERROR

                reason = make_error(
                    "test_execution_error",
                    "The test could not complete because of an execution error.",
                )

            if status != ExecutionStatus.PASSED:

                complete_skipped_steps(
                    test,
                    steps,
                )

                screenshot_url = (
                    await capture_failure_screenshot(
                        session
                    )
                )

            evidence = collect_browser_evidence(
                session
            )

    except asyncio.CancelledError:
        raise

    except Exception as exc:

        logger.warning(
            "Test browser lifecycle failed: %s",
            type(exc).__name__,
        )

        status = ExecutionStatus.ERROR

        reason = make_error(
            "browser_lifecycle_error",
            "The browser context could not be created or closed correctly.",
        )

        complete_skipped_steps(
            test,
            steps,
        )

    return make_test_result(
        test,
        status,
        steps,
        started,
        reason=reason,
        failed_step=failed_step,
        screenshot_url=screenshot_url,
        evidence=evidence,
    )


async def execute_test_suite(
    target_url: str,
    plan: TestPlan,
) -> ExecuteTestsResponse:

    started = time.monotonic()

    target_url = validate_test_target(
        target_url
    )

    # Revalidate the plan at the service boundary.
    plan = TestPlan.model_validate(
        plan.model_dump()
    )

    execution_id = uuid4().hex

    results = []

    suite_error = None

    try:

        async with asyncio.timeout(
            testing_config.suite_timeout_ms / 1000
        ):

            async with suite_browser() as browser:

                for test in plan.tests:

                    if not browser.is_connected():

                        results.append(
                            unexecuted_test(
                                test,
                                ExecutionStatus.ERROR,
                                make_error(
                                    "browser_disconnected",
                                    "The shared browser is unavailable.",
                                ),
                            )
                        )

                        continue

                    result = await execute_test_case(
                        browser,
                        target_url,
                        test,
                    )

                    results.append(result)

    except TimeoutError:

        suite_error = make_error(
            "suite_timeout",
            "The suite exceeded its execution deadline.",
        )

        remaining = plan.tests[len(results):]

        for index, test in enumerate(remaining):

            status = (
                ExecutionStatus.ERROR
                if index == 0
                else ExecutionStatus.SKIPPED
            )

            results.append(
                unexecuted_test(
                    test,
                    status,
                    suite_error,
                )
            )

    except asyncio.CancelledError:
        raise

    except Exception as exc:

        logger.warning(
            "Test suite failed: %s",
            type(exc).__name__,
        )

        suite_error = make_error(
            "suite_execution_error",
            "The browser test suite could not complete.",
        )

        for test in plan.tests[len(results):]:

            results.append(
                unexecuted_test(
                    test,
                    ExecutionStatus.ERROR,
                    suite_error,
                )
            )

    summary = TestSuiteSummary.from_results(
        results
    )

    return ExecuteTestsResponse(
        execution_id=execution_id,
        plan_id=plan.plan_id,
        target_url=target_url,
        summary=summary,
        results=results,
        duration_ms=elapsed_ms(started),
        error=suite_error,
    )
