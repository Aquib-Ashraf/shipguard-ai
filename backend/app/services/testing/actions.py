import asyncio
import time

from dataclasses import dataclass

from playwright.async_api import (
    Error as PlaywrightError,
    TimeoutError as PlaywrightTimeoutError,
)

from app.core.testing_config import testing_config

from app.schemas.test_plan import (
    ActionType,
    TestStep,
)

from app.schemas.test_execution import (
    ExecutionError,
    ExecutionStatus,
    StepExecutionResult,
)

from app.services.testing.browser_session import (
    TestBrowserSession,
)

from app.services.testing.errors import (
    InvalidTestError,
    InconclusiveError,
    ExecutionInfrastructureError,
)

from app.services.testing.navigation import (
    navigate,
    resolve_navigation_url,
    ensure_authorized_page,
)

from app.services.testing.selectors import (
    resolve_locator,
    require_unique,
    count_matches,
)


@dataclass
class Observation:
    expected: str | int | bool | None = None
    actual: str | int | bool | None = None
    passed: bool = True


def normalize_text(value: str) -> str:
    return " ".join(value.split())


def bounded(value):

    if isinstance(value, str):
        return value[:2000]

    return value


def expected_for_step(step):

    if step.action == "assert_visible":
        return True

    if step.action == "assert_hidden":
        return False

    if step.action == "assert_value":
        return "[redacted]"

    if step.action == "fill":
        return "Input filled"

    if step.action == "click":
        return "Element clicked"

    if step.action == "navigate":
        return step.path

    return getattr(step, "expected", None)


async def observe_assertion(
    session: TestBrowserSession,
    step: TestStep,
) -> Observation:

    page = session.page
    action = step.action

    ensure_authorized_page(
        page,
        session.target_url,
        session.evidence,
    )

    if action == "assert_url":

        expected = resolve_navigation_url(
            session.target_url,
            step.expected,
        )

        actual = page.url

        return Observation(
            expected=expected,
            actual=actual,
            passed=actual == expected,
        )

    if action == "assert_http_status":

        state = session.navigation

        if (
            state.http_status is None
            or state.url != page.url
        ):
            raise InconclusiveError(
                "missing_http_evidence",
                "No matching document response is available.",
            )

        return Observation(
            expected=step.expected,
            actual=state.http_status,
            passed=state.http_status == step.expected,
        )

    locator = await resolve_locator(
        page,
        step.selector,
    )

    count = await count_matches(locator)

    if action == "assert_count":

        return Observation(
            expected=step.expected,
            actual=count,
            passed=count == step.expected,
        )

    if count > 1:
        raise InvalidTestError(
            "ambiguous_selector",
            "The assertion selector matches multiple elements.",
        )

    if action in {
        "assert_visible",
        "assert_hidden",
    }:

        visible = (
            count == 1
            and await locator.is_visible()
        )

        expected = action == "assert_visible"

        return Observation(
            expected=expected,
            actual=visible,
            passed=visible == expected,
        )

    if count == 0:
        raise InconclusiveError(
            "element_not_found",
            "The assertion target could not be located.",
        )

    if action in {
        "assert_enabled",
        "assert_disabled",
        "assert_editable",
        "assert_not_empty",
    }:
        if action == "assert_enabled":
            actual = await locator.is_enabled()

        elif action == "assert_disabled":
            actual = await locator.is_disabled()

        elif action == "assert_editable":
            actual = await locator.is_editable()

        else:
            value = await locator.input_value(
                timeout=testing_config.action_timeout_ms,
            )
            actual = bool(value.strip())

        return Observation(
            expected=True,
            actual=actual,
            passed=actual,
        )

    if action == "assert_text":

        actual = normalize_text(
            await locator.inner_text(
                timeout=testing_config.action_timeout_ms,
            )
        )

        expected = normalize_text(
            step.expected
        )

        if step.match == "contains":
            passed = expected in actual
        else:
            passed = actual == expected

        return Observation(
            expected=expected,
            actual=actual,
            passed=passed,
        )

    if action == "assert_value":

        # Compare values in memory without exposing
        # input contents in execution evidence.
        actual = await locator.input_value(
            timeout=testing_config.action_timeout_ms,
        )

        passed = actual == step.expected

        return Observation(
            expected="[redacted]",
            actual=(
                "[matches expected value]"
                if passed
                else "[does not match expected value]"
            ),
            passed=passed,
        )

    raise InvalidTestError(
        "unsupported_assertion",
        "The assertion is not supported.",
    )


async def evaluate_assertion(
    session: TestBrowserSession,
    step: TestStep,
) -> Observation:

    deadline = (
        time.monotonic()
        + testing_config.assertion_timeout_ms / 1000
    )

    last_observation = None

    while True:

        try:
            observation = await observe_assertion(
                session,
                step,
            )

            last_observation = observation

            if observation.passed:
                return observation

        except InconclusiveError:

            if time.monotonic() >= deadline:
                raise

        if time.monotonic() >= deadline:

            if last_observation is not None:
                return last_observation

            raise InconclusiveError(
                "insufficient_assertion_evidence",
                "The assertion could not be evaluated.",
            )

        await asyncio.sleep(0.1)


async def perform_action(
    session: TestBrowserSession,
    step: TestStep,
) -> Observation:

    from app.services.targets.execution_policy import (
        validate_external_step,
    )

    validate_external_step(session.target_url, step)

    page = session.page

    if step.action != "navigate":
        ensure_authorized_page(
            page,
            session.target_url,
            session.evidence,
        )

    if step.action.startswith("assert_"):

        return await evaluate_assertion(
            session,
            step,
        )

    if step.action == "navigate":

        expected = resolve_navigation_url(
            session.target_url,
            step.path,
        )

        await navigate(
            page,
            session.target_url,
            step.path,
            session.evidence,
            session.navigation,
        )

        return Observation(
            expected=expected,
            actual=page.url,
            passed=page.url == expected,
        )

    if step.action not in {"click", "fill"}:
        raise InvalidTestError(
            "unsupported_action",
            "The browser action is not supported.",
        )

    locator = await resolve_locator(
        page,
        step.selector,
    )

    await require_unique(
        locator,
        wait=True,
    )

    if step.action == "click":

        await locator.click(
            timeout=testing_config.action_timeout_ms,
        )

        await page.wait_for_load_state(
            "domcontentloaded",
            timeout=testing_config.navigation_timeout_ms,
        )

        ensure_authorized_page(
            page,
            session.target_url,
            session.evidence,
        )

        return Observation(
            expected="Element clicked",
            actual="Element clicked",
        )

    if step.action == "fill":

        await locator.fill(
            step.value,
            timeout=testing_config.action_timeout_ms,
        )

        ensure_authorized_page(
            page,
            session.target_url,
            session.evidence,
        )

        return Observation(
            expected="Input filled",
            actual="Input filled",
        )

    raise InvalidTestError(
        "unsupported_action",
        "The browser action is not supported.",
    )


async def execute_step(
    session: TestBrowserSession,
    step: TestStep,
) -> StepExecutionResult:

    started = time.monotonic()

    status = ExecutionStatus.PASSED
    error = None

    expected = expected_for_step(step)
    actual = None

    try:

        observation = await perform_action(
            session,
            step,
        )

        expected = observation.expected
        actual = observation.actual

        if not observation.passed:

            status = ExecutionStatus.FAILED

            error = ExecutionError(
                code="assertion_failed",
                message=(
                    "The observed behavior did not "
                    "match the expected behavior."
                ),
            )

    except InvalidTestError as exc:

        status = ExecutionStatus.INVALID_TEST

        error = ExecutionError(
            code=exc.code,
            message=exc.message,
        )

    except InconclusiveError as exc:

        status = ExecutionStatus.INCONCLUSIVE

        error = ExecutionError(
            code=exc.code,
            message=exc.message,
        )

    except ExecutionInfrastructureError as exc:

        status = ExecutionStatus.ERROR

        error = ExecutionError(
            code=exc.code,
            message=exc.message,
        )

    except PlaywrightTimeoutError:

        status = ExecutionStatus.INCONCLUSIVE

        error = ExecutionError(
            code="action_timeout",
            message=(
                "The operation did not complete "
                "within the configured timeout."
            ),
        )

    except PlaywrightError as exc:

        message = str(exc).lower()

        if "strict mode violation" in message:

            status = ExecutionStatus.INVALID_TEST

            error = ExecutionError(
                code="ambiguous_selector",
                message=(
                    "The selector matched multiple elements."
                ),
            )

        elif any(
            marker in message
            for marker in (
                "not an input",
                "not an editable",
                "cannot fill input",
                "not a valid selector",
            )
        ):

            status = ExecutionStatus.INVALID_TEST

            error = ExecutionError(
                code="invalid_action_target",
                message=(
                    "The selected element does not "
                    "support this operation."
                ),
            )

        else:

            status = ExecutionStatus.ERROR

            error = ExecutionError(
                code="browser_execution_error",
                message=(
                    "The browser could not complete "
                    "the operation."
                ),
            )

    except Exception:

        status = ExecutionStatus.ERROR

        error = ExecutionError(
            code="unexpected_execution_error",
            message=(
                "An unexpected execution error occurred."
            ),
        )

    # A blocked navigation takes precedence over
    # an ordinary action or assertion result.
    if session.evidence.navigation_blocked:

        status = ExecutionStatus.INVALID_TEST

        error = ExecutionError(
            code="unauthorized_navigation",
            message=(
                "An unauthorized navigation was blocked."
            ),
        )

    page_url = None

    try:

        current_url = session.page.url

        ensure_authorized_page(
            session.page,
            session.target_url,
            session.evidence,
        )

        page_url = current_url

    except Exception:
        pass

    return StepExecutionResult(
        step_id=step.step_id,
        action=ActionType(step.action),
        description=step.description,
        status=status,
        selector=getattr(step, "selector", None),
        expected=bounded(expected),
        actual=bounded(actual),
        page_url=page_url,
        duration_ms=int(
            (time.monotonic() - started) * 1000
        ),
        error=error,
    )
