import json
import unittest

from unittest.mock import AsyncMock, patch

from app.schemas.test_plan import TestPlan

from app.services.ai.planner import (
    AIPlanner,
    PlanningResult,
    combine_token_usage,
)

from app.services.ai.gemini_client import (
    GeminiGeneration,
    TokenUsage,
)

from app.services.ai.errors import (
    AIPlanningError,
    GeminiAuthenticationError,
    GeminiInvalidResponseError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    TestPlanValidationError,
)


TARGET = "http://127.0.0.1:5173/demo/buggy"

MOCK_CONTEXT = {
    "website_data_trust": "untrusted",
    "website_data": {
        "page_title": "Example website",
    },
}


def make_payload():
    return {
        "plan_id": "generated-plan",
        "name": "Generated website tests",
        "description": "Check visible website behavior.",
        "tests": [
            {
                "test_id": "test-1",
                "name": "Homepage visibility",
                "description": "Verify the main page.",
                "expected_behavior": (
                    "[OBJECTIVE] Main content is visible."
                ),
                "steps": [
                    {
                        "step_id": "step-1",
                        "description": "Check main content.",
                        "action": "assert_visible",
                        "selector": {
                            "strategy": "role",
                            "value": "main",
                        },
                    }
                ],
            }
        ],
    }


def make_generation(text=None):
    return GeminiGeneration(
        text=(
            json.dumps(make_payload())
            if text is None
            else text
        ),
        model="mock-gemini",
        duration_ms=100,
        token_usage=TokenUsage(
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
            thinking_tokens=0,
        ),
    )


class AIPlannerTests(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):

        self.client = AsyncMock()

        self.planner = AIPlanner(
            client=self.client
        )

        self.context_patch = patch(
            "app.services.ai.planner."
            "build_discovery_context",
            return_value=MOCK_CONTEXT,
        )

        self.context_patch.start()

        self.addCleanup(
            self.context_patch.stop
        )

    async def generate(
        self,
        requirements=None,
        target=TARGET,
    ):

        return await self.planner.generate_plan(
            target_url=target,
            discovery={},
            expected_functionality=requirements,
        )

    async def test_valid_plan_first_attempt(self):

        self.client.generate.return_value = (
            make_generation()
        )

        result = await self.generate()

        self.assertIsInstance(
            result,
            PlanningResult,
        )

        self.assertIsInstance(
            result.plan,
            TestPlan,
        )

        self.assertEqual(result.attempts, 1)

        self.assertEqual(
            result.generated_test_count,
            1,
        )

        self.assertEqual(
            result.model,
            "mock-gemini",
        )

        self.client.generate.assert_awaited_once()

    async def test_regeneration_after_invalid_json(self):

        self.client.generate.side_effect = [
            make_generation("{invalid"),
            make_generation(),
        ]

        result = await self.generate()

        self.assertEqual(result.attempts, 2)

        self.assertEqual(
            self.client.generate.await_count,
            2,
        )

    async def test_regeneration_receives_feedback(self):

        self.client.generate.side_effect = [
            make_generation("{}"),
            make_generation(),
        ]

        await self.generate()

        second_call = (
            self.client.generate.await_args_list[1]
        )

        prompt = json.loads(
            second_call.kwargs["prompt"]
        )

        self.assertIn(
            "regeneration",
            prompt,
        )

        self.assertTrue(
            prompt["regeneration"][
                "validation_feedback"
            ]
        )

    async def test_two_invalid_responses_fail(self):

        self.client.generate.return_value = (
            make_generation("{}")
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

        self.assertEqual(
            self.client.generate.await_count,
            2,
        )

    async def test_no_fallback_plan(self):

        self.client.generate.return_value = (
            make_generation("not json")
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

    async def test_incomplete_response_regenerated(self):

        self.client.generate.side_effect = [
            GeminiInvalidResponseError(),
            make_generation(),
        ]

        result = await self.generate()

        self.assertEqual(result.attempts, 2)

    async def test_two_incomplete_responses_fail(self):

        self.client.generate.side_effect = (
            GeminiInvalidResponseError()
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

        self.assertEqual(
            self.client.generate.await_count,
            2,
        )

    async def test_authentication_error_not_retried(self):

        self.client.generate.side_effect = (
            GeminiAuthenticationError()
        )

        with self.assertRaises(
            GeminiAuthenticationError
        ):
            await self.generate()

        self.client.generate.assert_awaited_once()

    async def test_rate_limit_not_retried(self):

        self.client.generate.side_effect = (
            GeminiRateLimitError()
        )

        with self.assertRaises(
            GeminiRateLimitError
        ):
            await self.generate()

        self.client.generate.assert_awaited_once()

    async def test_timeout_not_retried(self):

        self.client.generate.side_effect = (
            GeminiTimeoutError()
        )

        with self.assertRaises(
            GeminiTimeoutError
        ):
            await self.generate()

        self.client.generate.assert_awaited_once()

    async def test_unauthorized_target_rejected(self):

        with self.assertRaises(AIPlanningError):
            await self.generate(
                target="https://example.com"
            )

        self.client.generate.assert_not_awaited()

    async def test_unauthorized_navigation_rejected(self):

        payload = make_payload()

        payload["tests"][0]["steps"].insert(
            0,
            {
                "step_id": "navigate-1",
                "description": "Navigate to another page.",
                "action": "navigate",
                "path": "/api/health",
            },
        )

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

        self.assertEqual(
            self.client.generate.await_count,
            2,
        )

    async def test_unauthorized_url_assertion_rejected(self):

        payload = make_payload()

        payload["tests"][0]["steps"] = [
            {
                "step_id": "step-1",
                "description": "Verify URL.",
                "action": "assert_url",
                "expected": "/api/health",
            }
        ]

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

    async def test_target_independent_navigation(self):

        payload = make_payload()

        payload["tests"][0]["steps"].insert(
            0,
            {
                "step_id": "navigate-1",
                "description": "Open target.",
                "action": "navigate",
                "path": ".",
            },
        )

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        result = await self.generate()

        self.assertEqual(
            result.plan.tests[0].steps[0].path,
            ".",
        )

    async def test_requirement_without_user_input_rejected(self):

        payload = make_payload()

        payload["tests"][0]["expected_behavior"] = (
            "[REQUIREMENT] Main content is visible."
        )

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        with self.assertRaises(
            TestPlanValidationError
        ):
            await self.generate()

    async def test_requirement_with_user_input_accepted(self):

        payload = make_payload()

        payload["tests"][0]["expected_behavior"] = (
            "[REQUIREMENT] Main content is visible."
        )

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        result = await self.generate(
            requirements="Main content must be visible."
        )

        self.assertEqual(result.attempts, 1)

    async def test_token_usage_accumulates(self):

        self.client.generate.side_effect = [
            make_generation("{}"),
            make_generation(),
        ]

        result = await self.generate()

        self.assertEqual(
            result.token_usage.input_tokens,
            200,
        )

        self.assertEqual(
            result.token_usage.output_tokens,
            100,
        )

        self.assertEqual(
            result.token_usage.total_tokens,
            300,
        )

    async def test_missing_token_usage_not_fabricated(self):

        usage = combine_token_usage([
            TokenUsage(),
            TokenUsage(total_tokens=150),
        ])

        self.assertIsNone(
            usage.total_tokens
        )

    async def test_plan_preserved(self):

        payload = make_payload()

        self.client.generate.return_value = (
            make_generation(json.dumps(payload))
        )

        result = await self.generate()

        expected = TestPlan.model_validate(
            payload
        )

        self.assertEqual(
            result.plan.model_dump(),
            expected.model_dump(),
        )


if __name__ == "__main__":
    unittest.main()