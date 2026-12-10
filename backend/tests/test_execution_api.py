import asyncio
import unittest

from copy import deepcopy
from unittest.mock import AsyncMock, patch

import httpx

from app.main import app

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    TestSuiteSummary,
    TestExecutionResult,
    StepExecutionResult,
    ExecutionStatus,
    FailureEvidence,
    ExecutionError,
)

from app.schemas.test_plan import ActionType


MODULE = "app.api.test_execution"

TARGET = "http://127.0.0.1:5173/demo/fixed"

PAYLOAD = {
    "url": TARGET,
    "plan": {
        "plan_id": "api-test",
        "name": "API verification",
        "description": "Verify execution endpoint",
        "tests": [
            {
                "test_id": "homepage",
                "name": "Homepage loads",
                "description": "Verify homepage response",
                "expected_behavior": "HTTP 200",
                "steps": [
                    {
                        "step_id": "status",
                        "description": "Verify HTTP status",
                        "action": "assert_http_status",
                        "expected": 200,
                    }
                ],
            }
        ],
    },
}


def create_response(failed=False):

    status = (
        ExecutionStatus.FAILED
        if failed
        else ExecutionStatus.PASSED
    )

    error = (
        ExecutionError(
            code="assertion_failed",
            message="HTTP status mismatch",
        )
        if failed
        else None
    )

    step = StepExecutionResult(
        step_id="status",
        action=ActionType.ASSERT_HTTP_STATUS,
        description="Verify HTTP status",
        status=status,
        expected=200,
        actual=404 if failed else 200,
        duration_ms=10,
        error=error,
    )

    failure = (
        FailureEvidence(
            test_id="homepage",
            test_name="Homepage loads",
            failed_step_id="status",
            failed_action=ActionType.ASSERT_HTTP_STATUS,
            expected=200,
            actual=404,
            duration_ms=10,
            reason=error,
        )
        if failed
        else None
    )

    result = TestExecutionResult(
        test_id="homepage",
        name="Homepage loads",
        description="Verify homepage response",
        expected_behavior="HTTP 200",
        status=status,
        steps=[step],
        duration_ms=10,
        failure=failure,
    )

    return ExecuteTestsResponse(
        execution_id="verification-id",
        plan_id="api-test",
        target_url=TARGET,
        summary=TestSuiteSummary.from_results(
            [result]
        ),
        results=[result],
        duration_ms=20,
    )


class ExecutionAPITests(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(
                app=app
            ),
            base_url="http://testserver",
        )

        self.addAsyncCleanup(
            self.client.aclose
        )

        self.executor = AsyncMock(
            return_value=create_response()
        )

        patcher = patch(
            f"{MODULE}.execute_test_suite",
            self.executor,
        )

        patcher.start()

        self.addCleanup(
            patcher.stop
        )

    async def post(self, payload=None):

        return await self.client.post(
            "/api/execute-tests",
            json=(
                deepcopy(PAYLOAD)
                if payload is None
                else payload
            ),
        )

    async def test_successful_execution(self):

        response = await self.post()

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            response.json()["summary"]["passed"],
            1,
        )

        self.executor.assert_awaited_once()

    async def test_failed_assertion_returns_200(self):

        self.executor.return_value = (
            create_response(failed=True)
        )

        response = await self.post()

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            response.json()["summary"]["failed"],
            1,
        )

    async def test_missing_plan(self):

        response = await self.post({
            "url": TARGET
        })

        self.assertEqual(
            response.status_code,
            422,
        )

        self.executor.assert_not_awaited()

    async def test_unsupported_action(self):

        payload = deepcopy(PAYLOAD)

        payload["plan"]["tests"][0]["steps"][0][
            "action"
        ] = "execute_javascript"

        response = await self.post(payload)

        self.assertEqual(
            response.status_code,
            422,
        )

        self.executor.assert_not_awaited()

    async def test_empty_test_plan(self):

        payload = deepcopy(PAYLOAD)

        payload["plan"]["tests"] = []

        response = await self.post(payload)

        self.assertEqual(
            response.status_code,
            422,
        )

    async def test_excessive_test_count(self):

        payload = deepcopy(PAYLOAD)

        original = payload["plan"]["tests"][0]

        payload["plan"]["tests"] = [
            {
                **deepcopy(original),
                "test_id": f"test-{index}",
            }
            for index in range(11)
        ]

        response = await self.post(payload)

        self.assertEqual(
            response.status_code,
            422,
        )

    async def test_unauthorized_target(self):

        payload = deepcopy(PAYLOAD)

        payload["url"] = "https://example.com"

        response = await self.post(payload)

        self.assertEqual(
            response.status_code,
            403,
        )

        self.executor.assert_not_awaited()

    async def test_unauthorized_local_path(self):

        payload = deepcopy(PAYLOAD)

        payload["url"] = (
            "http://127.0.0.1:5173/"
        )

        response = await self.post(payload)

        self.assertEqual(
            response.status_code,
            403,
        )

        self.executor.assert_not_awaited()

    async def test_no_cache_header(self):

        response = await self.post()

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )

    async def test_internal_error(self):

        self.executor.side_effect = RuntimeError(
            "private internal exception"
        )

        response = await self.post()

        self.assertEqual(
            response.status_code,
            500,
        )

        self.assertNotIn(
            "private internal exception",
            response.text,
        )

    async def test_lock_released_after_error(self):

        self.executor.side_effect = RuntimeError(
            "controlled failure"
        )

        first = await self.post()

        self.assertEqual(
            first.status_code,
            500,
        )

        self.executor.side_effect = None

        second = await self.post()

        self.assertEqual(
            second.status_code,
            200,
        )

    async def test_concurrent_execution_rejected(self):

        started = asyncio.Event()
        release = asyncio.Event()

        async def slow_executor(*args):

            started.set()

            await release.wait()

            return create_response()

        self.executor.side_effect = slow_executor

        first_task = asyncio.create_task(
            self.post()
        )

        try:

            await asyncio.wait_for(
                started.wait(),
                timeout=2,
            )

            second = await self.post()

            self.assertEqual(
                second.status_code,
                429,
            )

            self.assertEqual(
                second.headers["retry-after"],
                "5",
            )

        finally:

            release.set()

            first = await first_task

        self.assertEqual(
            first.status_code,
            200,
        )

    async def test_openapi_registration(self):

        response = await self.client.get(
            "/openapi.json"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertIn(
            "/api/execute-tests",
            response.json()["paths"],
        )


if __name__ == "__main__":
    unittest.main()
