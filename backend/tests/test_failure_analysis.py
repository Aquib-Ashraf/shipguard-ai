
import json
import unittest

from unittest.mock import AsyncMock

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    TestExecutionResult,
    TestSuiteSummary,
    StepExecutionResult,
    FailureEvidence,
    ExecutionError,
    ExecutionStatus,
)

from app.schemas.test_plan import ActionType

from app.services.ai.gemini_client import (
    GeminiGeneration,
    TokenUsage,
)

from app.services.ai.errors import (
    GeminiUnavailableError,
)

from app.services.analysis.service import (
    FailureAnalyzer,
)

from app.services.analysis.context import (
    get_confirmed_failures,
)


def make_execution(
    status=ExecutionStatus.FAILED,
    action=ActionType.ASSERT_HTTP_STATUS,
):

    reason = ExecutionError(
        code="assertion_failed",
        message="Observed HTTP status differs.",
    )

    step = StepExecutionResult(
        step_id="step-1",
        action=action,
        description="Verify page response",
        status=status,
        expected=200,
        actual=(
            200
            if status == ExecutionStatus.PASSED
            else 404
        ),
        error=(
            None
            if status == ExecutionStatus.PASSED
            else reason
        ),
    )

    failure = None

    if status != ExecutionStatus.PASSED:

        failure = FailureEvidence(
            test_id="test-1",
            test_name="Verify navigation",
            failed_step_id="step-1",
            failed_action=action,
            expected=200,
            actual=404,
            reason=reason,
        )

    test = TestExecutionResult(
        test_id="test-1",
        name="Verify navigation",
        description="Check navigation response",
        expected_behavior=(
            "[REQUIREMENT] Page returns HTTP 200"
        ),
        status=status,
        steps=[step],
        failure=failure,
    )

    return ExecuteTestsResponse(
        execution_id="execution-1",
        plan_id="plan-1",
        target_url=(
            "http://127.0.0.1:5173/demo/buggy"
        ),
        summary=TestSuiteSummary.from_results(
            [test]
        ),
        results=[test],
        duration_ms=100,
    )


def valid_analysis(test_id="test-1"):

    return {
        "analyses": [{
            "test_id": test_id,
            "bug_title": "Navigation response failure",
            "category": "navigation",
            "assessment": "likely_application_defect",
            "severity": "medium",
            "observed_behavior": (
                "HTTP 404 was observed."
            ),
            "failure_explanation": (
                "Expected HTTP 200 but received 404."
            ),
            "possible_root_cause": (
                "The destination may be unavailable."
            ),
            "suggested_fix": (
                "Verify the destination route "
                "and its response handling."
            ),
            "reproduction_steps": [
                "Execute the navigation test.",
                "Inspect the HTTP response status.",
            ],
            "limitations": (
                "Source code was not inspected."
            ),
        }]
    }


class FailureAnalysisTests(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):

        self.client = AsyncMock()

        self.analyzer = FailureAnalyzer(
            client=self.client
        )

    def set_generation(self, data):

        self.client.generate.return_value = (
            GeminiGeneration(
                text=json.dumps(data),
                model="test-model",
                duration_ms=100,
                token_usage=TokenUsage(),
            )
        )

    async def test_successful_analysis(self):

        execution = make_execution()

        original = execution.model_dump_json()

        self.set_generation(valid_analysis())

        result = await self.analyzer.analyze(
            execution=execution
        )

        self.assertEqual(
            result.status,
            "completed",
        )

        self.assertEqual(
            len(result.analyses),
            1,
        )

        self.client.generate.assert_awaited_once()

        self.assertEqual(
            execution.model_dump_json(),
            original,
        )

    async def test_no_failures_skips_gemini(self):

        result = await self.analyzer.analyze(
            execution=make_execution(
                ExecutionStatus.PASSED
            )
        )

        self.assertEqual(
            result.status,
            "skipped",
        )

        self.client.generate.assert_not_awaited()

    async def test_invalid_tests_are_excluded(self):

        result = await self.analyzer.analyze(
            execution=make_execution(
                ExecutionStatus.INVALID_TEST
            )
        )

        self.assertEqual(
            result.status,
            "skipped",
        )

        self.client.generate.assert_not_awaited()

    async def test_infrastructure_errors_excluded(self):

        result = await self.analyzer.analyze(
            execution=make_execution(
                ExecutionStatus.ERROR
            )
        )

        self.assertEqual(
            result.status,
            "skipped",
        )

        self.client.generate.assert_not_awaited()

    async def test_inconclusive_tests_excluded(self):

        result = await self.analyzer.analyze(
            execution=make_execution(
                ExecutionStatus.INCONCLUSIVE
            )
        )

        self.assertEqual(
            result.status,
            "skipped",
        )

        self.client.generate.assert_not_awaited()

    async def test_skipped_tests_excluded(self):

        result = await self.analyzer.analyze(
            execution=make_execution(
                ExecutionStatus.SKIPPED
            )
        )

        self.assertEqual(
            result.status,
            "skipped",
        )

        self.client.generate.assert_not_awaited()

    async def test_provider_failure_preserves_results(self):

        execution = make_execution()

        original = execution.model_dump_json()

        self.client.generate.side_effect = (
            GeminiUnavailableError()
        )

        result = await self.analyzer.analyze(
            execution=execution
        )

        self.assertEqual(
            result.status,
            "unavailable",
        )

        self.assertEqual(
            result.error_code,
            "gemini_unavailable",
        )

        self.assertEqual(
            execution.model_dump_json(),
            original,
        )

    async def test_unknown_test_id_rejected(self):

        self.set_generation(
            valid_analysis("invented-test")
        )

        result = await self.analyzer.analyze(
            execution=make_execution()
        )

        self.assertEqual(
            result.status,
            "unavailable",
        )

    async def test_duplicate_analysis_rejected(self):

        data = valid_analysis()

        data["analyses"].append(
            data["analyses"][0].copy()
        )

        self.set_generation(data)

        result = await self.analyzer.analyze(
            execution=make_execution()
        )

        self.assertEqual(
            result.status,
            "unavailable",
        )

    async def test_invalid_severity_rejected(self):

        data = valid_analysis()

        data["analyses"][0]["severity"] = (
            "invented-severity"
        )

        self.set_generation(data)

        result = await self.analyzer.analyze(
            execution=make_execution()
        )

        self.assertEqual(
            result.status,
            "unavailable",
        )

    def test_non_assertion_failure_excluded(self):

        execution = make_execution(
            action=ActionType.CLICK
        )

        self.assertEqual(
            get_confirmed_failures(execution),
            [],
        )


if __name__ == "__main__":
    unittest.main()
