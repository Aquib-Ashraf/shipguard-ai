import unittest

from unittest.mock import patch
from types import SimpleNamespace

from pydantic import TypeAdapter

from playwright.async_api import async_playwright

from app.schemas.test_plan import TestStep

from app.schemas.test_execution import (
    ExecutionStatus,
)

from app.services.testing.actions import (
    execute_step,
)

from app.services.testing.navigation import (
    NavigationState,
)


STEP_ADAPTER = TypeAdapter(TestStep)

TARGET = "http://127.0.0.1:5173/demo/fixed"

FIXTURE = """
<!DOCTYPE html>
<html>
<body>

    <h1 data-testid="heading">Testing Fixture</h1>

    <label for="email">Email</label>
    <input id="email" data-testid="email-input">

    <button
        data-testid="submit-button"
        onclick="document.getElementById('result').textContent='Submitted'"
    >
        Submit
    </button>

    <p id="result" data-testid="result">Waiting</p>

    <button data-testid="duplicate">First</button>
    <button data-testid="duplicate">Second</button>

    <div data-testid="hidden-element" hidden>
        Hidden content
    </div>

    <section data-testid="group-a">
        <button data-testid="item">Item A</button>
    </section>

    <section data-testid="group-b">
        <button data-testid="item">Item B</button>
    </section>

</body>
</html>
"""


class TestingActionTests(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        self.playwright = await async_playwright().start()

        self.addAsyncCleanup(
            self.playwright.stop
        )

        self.browser = await self.playwright.chromium.launch(
            headless=True
        )

        self.addAsyncCleanup(
            self.browser.close
        )

        self.context = await self.browser.new_context()

        self.addAsyncCleanup(
            self.context.close
        )

        self.page = await self.context.new_page()

        async def fixture_route(route):

            await route.fulfill(
                status=200,
                content_type="text/html",
                body=FIXTURE,
            )

        await self.context.route(
            TARGET,
            fixture_route,
        )

        await self.page.goto(TARGET)

        self.session = SimpleNamespace(
            page=self.page,
            target_url=TARGET,
            evidence=SimpleNamespace(
                navigation_blocked=False
            ),
            navigation=NavigationState(
                url=TARGET,
                http_status=200,
            ),
        )

        # Keep unsuccessful assertion tests fast.
        config = SimpleNamespace(
            action_timeout_ms=500,
            assertion_timeout_ms=500,
            navigation_timeout_ms=2000,
        )

        self.config_patch = patch(
            "app.services.testing.actions.testing_config",
            config,
        )

        self.config_patch.start()

        self.addCleanup(
            self.config_patch.stop
        )

    async def run_step(
        self,
        action,
        **parameters,
    ):

        step = STEP_ADAPTER.validate_python({
            "step_id": "step-1",
            "description": "Verify browser action",
            "action": action,
            **parameters,
        })

        return await execute_step(
            self.session,
            step,
        )

    def selector(self, value):

        return {
            "strategy": "testid",
            "value": value,
        }

    async def test_click(self):

        result = await self.run_step(
            "click",
            selector=self.selector(
                "submit-button"
            ),
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

        self.assertEqual(
            await self.page.locator("#result").inner_text(),
            "Submitted",
        )

    async def test_fill(self):

        result = await self.run_step(
            "fill",
            selector=self.selector(
                "email-input"
            ),
            value="demo@example.com",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

        self.assertEqual(
            await self.page.locator("#email").input_value(),
            "demo@example.com",
        )

        self.assertNotIn(
            "demo@example.com",
            result.model_dump_json(),
        )

    async def test_visible(self):

        result = await self.run_step(
            "assert_visible",
            selector=self.selector("heading"),
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_hidden(self):

        result = await self.run_step(
            "assert_hidden",
            selector=self.selector(
                "hidden-element"
            ),
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_absent_is_hidden(self):

        result = await self.run_step(
            "assert_hidden",
            selector=self.selector("absent"),
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_text_matches(self):

        result = await self.run_step(
            "assert_text",
            selector=self.selector("heading"),
            expected="Testing Fixture",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_text_contains(self):

        result = await self.run_step(
            "assert_text",
            selector=self.selector("heading"),
            expected="Fixture",
            match="contains",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_text_mismatch(self):

        result = await self.run_step(
            "assert_text",
            selector=self.selector("heading"),
            expected="Incorrect heading",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.FAILED,
        )

        self.assertEqual(
            result.actual,
            "Testing Fixture",
        )

    async def test_count(self):

        result = await self.run_step(
            "assert_count",
            selector=self.selector("duplicate"),
            expected=2,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_count_mismatch(self):

        result = await self.run_step(
            "assert_count",
            selector=self.selector("duplicate"),
            expected=1,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.FAILED,
        )

        self.assertEqual(result.actual, 2)

    async def test_zero_count(self):

        result = await self.run_step(
            "assert_count",
            selector=self.selector("absent"),
            expected=0,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_value_redaction(self):

        await self.page.locator("#email").fill(
            "private-value"
        )

        result = await self.run_step(
            "assert_value",
            selector=self.selector("email-input"),
            expected="private-value",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

        self.assertNotIn(
            "private-value",
            result.model_dump_json(),
        )

    async def test_url(self):

        result = await self.run_step(
            "assert_url",
            expected=".",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_http_status(self):

        result = await self.run_step(
            "assert_http_status",
            expected=200,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_http_status_mismatch(self):

        self.session.navigation.http_status = 404

        result = await self.run_step(
            "assert_http_status",
            expected=200,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.FAILED,
        )

        self.assertEqual(result.actual, 404)

    async def test_missing_http_evidence(self):

        self.session.navigation.clear()

        result = await self.run_step(
            "assert_http_status",
            expected=200,
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.INCONCLUSIVE,
        )

    async def test_ambiguous_selector(self):

        result = await self.run_step(
            "click",
            selector=self.selector("duplicate"),
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.INVALID_TEST,
        )

    async def test_missing_element(self):

        result = await self.run_step(
            "assert_text",
            selector=self.selector("absent"),
            expected="Expected content",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.INCONCLUSIVE,
        )

    async def test_malformed_css(self):

        result = await self.run_step(
            "click",
            selector={
                "strategy": "css",
                "value": "[",
            },
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.INVALID_TEST,
        )

    async def test_scoped_selector(self):

        result = await self.run_step(
            "assert_text",
            selector={
                "strategy": "testid",
                "value": "item",
                "scope": {
                    "strategy": "testid",
                    "value": "group-b",
                },
            },
            expected="Item B",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_label_selector(self):

        result = await self.run_step(
            "fill",
            selector={
                "strategy": "label",
                "value": "Email",
            },
            value="demo@example.com",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_role_selector(self):

        result = await self.run_step(
            "click",
            selector={
                "strategy": "role",
                "value": "button",
                "name": "Submit",
            },
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_id_selector(self):

        result = await self.run_step(
            "assert_text",
            selector={
                "strategy": "id",
                "value": "result",
            },
            expected="Waiting",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.PASSED,
        )

    async def test_unauthorized_navigation(self):

        result = await self.run_step(
            "navigate",
            path="/api/health",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.INVALID_TEST,
        )

    async def test_browser_failure(self):

        await self.page.close()

        result = await self.run_step(
            "assert_text",
            selector=self.selector("heading"),
            expected="Testing Fixture",
        )

        self.assertEqual(
            result.status,
            ExecutionStatus.ERROR,
        )


if __name__ == "__main__":
    unittest.main()
