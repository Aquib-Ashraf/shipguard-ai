import logging
from pathlib import Path
from time import perf_counter

from playwright.async_api import expect

from app.core.browser_config import browser_settings
from app.schemas.browser_check import (
    BrowserAssertion,
    BrowserCheckResponse,
)
from app.services.browser import (
    BrowserServiceError,
    browser_service,
)


logger = logging.getLogger(__name__)

FIXTURE_PATH = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "browser_check.html"
)

TEST_VALUE = "ShipGuard AI"


def create_assertion(
    name: str,
    expected: str,
    actual: str,
) -> BrowserAssertion:
    return BrowserAssertion(
        name=name,
        expected=expected,
        actual=actual,
        passed=actual == expected,
    )


async def run_browser_check() -> BrowserCheckResponse:
    started_at = perf_counter()

    result = BrowserCheckResponse(
        status="error",
        duration_ms=0,
    )

    session = None

    try:
        html = FIXTURE_PATH.read_text(encoding="utf-8")

        async with browser_service.session() as session:
            page = session.page

            result.browser_version = session.browser_version

            await page.set_content(
                html,
                wait_until="load",
            )

            # Assertion 1: Page title
            result.page_title = await page.title()

            result.assertions.append(
                create_assertion(
                    name="Page title",
                    expected="ShipGuard AI Browser Check",
                    actual=result.page_title,
                )
            )

            # Assertion 2: Page heading
            result.page_heading = await page.locator(
                "h1"
            ).inner_text()

            result.assertions.append(
                create_assertion(
                    name="Page heading",
                    expected="Browser Automation Check",
                    actual=result.page_heading,
                )
            )

            input_field = page.get_by_test_id("test-input")
            button = page.get_by_test_id("submit-button")
            result_message = page.get_by_test_id("result")

            # Assertion 3: Initial result message
            initial_message = (
                await result_message.inner_text()
            ).strip()

            result.assertions.append(
                create_assertion(
                    name="Initial result message",
                    expected="Waiting for interaction",
                    actual=initial_message,
                )
            )

            # Fill the input field.
            await input_field.fill(TEST_VALUE)

            # Assertion 4: Actual input value
            actual_input = await input_field.input_value()

            result.assertions.append(
                create_assertion(
                    name="Input value",
                    expected=TEST_VALUE,
                    actual=actual_input,
                )
            )

            # Click the button.
            await button.click()

            expected_message = (
                f"Interaction successful: {TEST_VALUE}"
            )

            # Assertion 5: Updated result message
            try:
                await expect(result_message).to_have_text(
                    expected_message,
                    timeout=(
                        browser_settings.browser_action_timeout_ms
                    ),
                )
                message_passed = True

            except AssertionError:
                message_passed = False

            actual_message = (
                await result_message.inner_text()
            ).strip()

            result.assertions.append(
                BrowserAssertion(
                    name="Updated result message",
                    expected=expected_message,
                    actual=actual_message,
                    passed=(
                        message_passed
                        and actual_message == expected_message
                    ),
                )
            )

            # Capture evidence even if an assertion failed.
            screenshot = (
                await browser_service.capture_screenshot(page)
            )

            result.screenshot_url = (
                f"/artifacts/screenshots/{screenshot.name}"
            )

        # Determine status only after browser cleanup.
        result.javascript_errors = list(session.page_errors)

        all_assertions_passed = (
            len(result.assertions) == 5
            and all(
                assertion.passed
                for assertion in result.assertions
            )
        )

        if all_assertions_passed and not result.javascript_errors:
            result.status = "passed"
        else:
            result.status = "failed"

    except BrowserServiceError:
        logger.exception("Browser check execution failed")

        result.status = "error"
        result.error = (
            "Browser execution failed. "
            "Check the backend logs for details."
        )

    except Exception:
        logger.exception("Unexpected browser check failure")

        result.status = "error"
        result.error = (
            "An unexpected browser check error occurred. "
            "Check the backend logs for details."
        )

    finally:
        if session is not None:
            result.javascript_errors = list(
                session.page_errors
            )

        result.duration_ms = round(
            (perf_counter() - started_at) * 1000,
            2,
        )

    return result
