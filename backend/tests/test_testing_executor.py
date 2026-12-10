import asyncio
import unittest

from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from app.schemas.test_plan import (
    ActionType,
    TestPlan,
)

from app.schemas.test_execution import (
    ExecutionStatus,
    StepExecutionResult,
    ExecutionError,
)

from app.services.testing.executor import (
    execute_test_suite,
)


TARGET = "http://127.0.0.1:5173/demo/fixed"

MODULE = "app.services.testing.executor"


def create_plan():

    tests = []

    for index in range(1, 3):

        tests.append({
            "test_id": f"test-{index}",
            "name": f"Test {index}",
            "description": "Verify executor behavior",
            "expected_behavior": "Assertions pass",
            "steps": [
                {
                    "step_id": "first",
                    "description": "First assertion",
                    "action": "assert_http_status",
                    "expected": 200,
                },
                {
                    "step_id": "second",
                    "description": "Second assertion",
                    "action": "assert_url",
                    "expected": ".",
                },
            ],
        })

    return TestPlan.model_validate({
        "plan_id": "executor-verification",
        "name": "Executor verification",
        "description": "Controlled execution tests",
        "tests": tests,
    })


def step_result(
    step,
    status=ExecutionStatus.PASSED,
):

    error = None

    if status != ExecutionStatus.PASSED:

        error = ExecutionError(
            code="controlled_failure",
            message="Controlled verification failure",
        )

    return StepExecutionResult(
        step_id=step.step_id,
        action=ActionType(step.action),
        description=step.description,
        status=status,
        expected=200,
        actual=(
            200
            if status == ExecutionStatus.PASSED
            else 404
        ),
        duration_ms=1,
        error=error,
    )


class ExecutorTests(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        self.contexts_opened = 0
        self.contexts_closed = 0
        self.browser_closed = False

        self.browser = SimpleNamespace(
            is_connected=lambda: True
        )

        @asynccontextmanager
        async def fake_browser():

            try:
                yield self.browser

            finally:
                self.browser_closed = True

        @asynccontextmanager
        async def fake_session(
            browser,
            target_url,
        ):

            self.contexts_opened += 1

            session = SimpleNamespace(
                page=SimpleNamespace(
                    url=target_url
                ),
                evidence=SimpleNamespace(),
                navigation=SimpleNamespace(),
                target_url=target_url,
            )

            try:
                yield session

            finally:
                self.contexts_closed += 1

        self.action_mock = AsyncMock(
            side_effect=lambda session, step: (
                step_result(step)
            )
        )

        self.screenshot_mock = AsyncMock(
            return_value=(
                "/artifacts/screenshots/test.png"
            )
        )

        patches = {
            "suite_browser": fake_browser,
            "test_browser_session": fake_session,
            "navigate": AsyncMock(return_value=200),
            "execute_step": self.action_mock,
            "capture_failure_screenshot": (
                self.screenshot_mock
            ),
            "collect_browser_evidence": (
                lambda session: {
                    "page_url": TARGET,
                    "javascript_errors": [],
                    "failed_network_requests": [],
                }
            ),
        }

        for name, replacement in patches.items():

            patcher = patch(
                f"{MODULE}.{name}",
                replacement,
            )

            patcher.start()

            self.addCleanup(
                patcher.stop
            )

    async def test_all_pass(self):

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(result.summary.total, 2)
        self.assertEqual(result.summary.passed, 2)
        self.assertEqual(result.summary.failed, 0)

        self.assertEqual(
            self.action_mock.await_count,
            4,
        )

        self.screenshot_mock.assert_not_awaited()

    async def test_failure_stops_current_test(self):

        calls = 0

        async def controlled_action(
            session,
            step,
        ):

            nonlocal calls
            calls += 1

            status = (
                ExecutionStatus.FAILED
                if calls == 1
                else ExecutionStatus.PASSED
            )

            return step_result(
                step,
                status,
            )

        self.action_mock.side_effect = (
            controlled_action
        )

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(result.summary.failed, 1)
        self.assertEqual(result.summary.passed, 1)

        first = result.results[0]

        self.assertEqual(
            first.steps[0].status,
            ExecutionStatus.FAILED,
        )

        self.assertEqual(
            first.steps[1].status,
            ExecutionStatus.SKIPPED,
        )

        self.assertEqual(
            first.failure.failed_step_id,
            "first",
        )

        self.assertEqual(
            first.failure.actual,
            404,
        )

        self.assertIsNotNone(
            first.failure.screenshot_url
        )

        self.assertEqual(
            self.action_mock.await_count,
            3,
        )

    async def test_context_isolation_lifecycle(self):

        await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(
            self.contexts_opened,
            2,
        )

        self.assertEqual(
            self.contexts_closed,
            2,
        )

        self.assertTrue(
            self.browser_closed
        )

    async def test_invalid_test_classification(self):

        self.action_mock.side_effect = (
            lambda session, step: step_result(
                step,
                ExecutionStatus.INVALID_TEST,
            )
        )

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(result.summary.invalid, 2)
        self.assertEqual(result.summary.failed, 0)

    async def test_inconclusive_classification(self):

        self.action_mock.side_effect = (
            lambda session, step: step_result(
                step,
                ExecutionStatus.INCONCLUSIVE,
            )
        )

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(
            result.summary.inconclusive,
            2,
        )

        self.assertEqual(
            result.summary.failed,
            0,
        )

    async def test_error_classification(self):

        self.action_mock.side_effect = (
            lambda session, step: step_result(
                step,
                ExecutionStatus.ERROR,
            )
        )

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(result.summary.errors, 2)

    async def test_missing_screenshot(self):

        self.screenshot_mock.return_value = None

        self.action_mock.side_effect = (
            lambda session, step: step_result(
                step,
                ExecutionStatus.FAILED,
            )
        )

        result = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertEqual(result.summary.failed, 2)

        self.assertIsNone(
            result.results[0].failure.screenshot_url
        )

    async def test_test_timeout(self):

        async def slow_action(session, step):

            await asyncio.sleep(1)

            return step_result(step)

        self.action_mock.side_effect = slow_action

        config = SimpleNamespace(
            test_timeout_ms=20,
            suite_timeout_ms=2000,
        )

        with patch(
            f"{MODULE}.testing_config",
            config,
        ):

            result = await execute_test_suite(
                TARGET,
                create_plan(),
            )

        self.assertEqual(result.summary.errors, 2)

        self.assertEqual(
            result.results[0].failure.reason.code,
            "test_timeout",
        )

        self.assertEqual(
            self.contexts_closed,
            2,
        )

    async def test_suite_timeout(self):

        async def slow_action(session, step):

            await asyncio.sleep(1)

            return step_result(step)

        self.action_mock.side_effect = slow_action

        config = SimpleNamespace(
            test_timeout_ms=2000,
            suite_timeout_ms=20,
        )

        with patch(
            f"{MODULE}.testing_config",
            config,
        ):

            result = await execute_test_suite(
                TARGET,
                create_plan(),
            )

        self.assertEqual(result.summary.total, 2)
        self.assertEqual(result.summary.errors, 1)
        self.assertEqual(result.summary.skipped, 1)

        self.assertEqual(
            result.error.code,
            "suite_timeout",
        )

        self.assertTrue(
            self.browser_closed
        )

        self.assertEqual(
            self.contexts_opened,
            self.contexts_closed,
        )

    async def test_repeated_execution(self):

        first = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        second = await execute_test_suite(
            TARGET,
            create_plan(),
        )

        self.assertNotEqual(
            first.execution_id,
            second.execution_id,
        )

        self.assertEqual(
            first.summary,
            second.summary,
        )

        self.assertEqual(
            self.contexts_opened,
            self.contexts_closed,
        )


if __name__ == "__main__":
    unittest.main()
