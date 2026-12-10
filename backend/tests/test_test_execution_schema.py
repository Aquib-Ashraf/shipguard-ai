import unittest

from pydantic import ValidationError

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    ExecutionError,
    ExecutionStatus,
    FailureEvidence,
    StepExecutionResult,
    TestExecutionResult,
    TestSuiteSummary,
)


def make_step(status=ExecutionStatus.PASSED):
    return StepExecutionResult(
        step_id="step-1",
        action="assert_http_status",
        description="Verify HTTP response",
        status=status,
        expected=200,
        actual=(
            200
            if status == ExecutionStatus.PASSED
            else 404
        ),
        duration_ms=10,
        error=(
            None
            if status == ExecutionStatus.PASSED
            else ExecutionError(
                code="assertion_failed",
                message="Unexpected HTTP response",
            )
        ),
    )


def make_result(status, test_id="test-1"):
    failure = None

    if status != ExecutionStatus.PASSED:
        failure = FailureEvidence(
            test_id=test_id,
            test_name="Homepage test",
            reason=ExecutionError(
                code="test_unsuccessful",
                message="Test did not pass",
            ),
        )

    return TestExecutionResult(
        test_id=test_id,
        name="Homepage test",
        description="Inspect the homepage",
        expected_behavior="Homepage is available",
        status=status,
        steps=[make_step(status)],
        duration_ms=20,
        failure=failure,
    )


class TestExecutionSchemaTests(unittest.TestCase):

    def test_passed_result(self):
        result = make_result(
            ExecutionStatus.PASSED
        )

        self.assertIsNone(result.failure)

    def test_failed_result(self):
        result = make_result(
            ExecutionStatus.FAILED
        )

        self.assertIsNotNone(result.failure)

        self.assertEqual(
            result.steps[0].actual,
            404,
        )

    def test_all_statuses_counted(self):
        results = [
            make_result(
                status,
                test_id=f"test-{index}",
            )
            for index, status
            in enumerate(ExecutionStatus)
        ]

        summary = TestSuiteSummary.from_results(
            results
        )

        self.assertEqual(summary.total, 6)
        self.assertEqual(summary.passed, 1)
        self.assertEqual(summary.failed, 1)
        self.assertEqual(summary.invalid, 1)
        self.assertEqual(summary.errors, 1)
        self.assertEqual(summary.inconclusive, 1)
        self.assertEqual(summary.skipped, 1)

    def test_incorrect_summary_rejected(self):
        with self.assertRaises(ValidationError):
            TestSuiteSummary(
                total=8,
                passed=4,
                failed=3,
            )

    def test_negative_count_rejected(self):
        with self.assertRaises(ValidationError):
            TestSuiteSummary(
                total=0,
                passed=-1,
            )

    def test_unsuccessful_step_requires_reason(self):
        with self.assertRaises(ValidationError):
            StepExecutionResult(
                step_id="step-1",
                action="click",
                description="Click button",
                status=ExecutionStatus.ERROR,
            )

    def test_passed_step_cannot_have_error(self):
        with self.assertRaises(ValidationError):
            StepExecutionResult(
                step_id="step-1",
                action="click",
                description="Click button",
                status=ExecutionStatus.PASSED,
                error=ExecutionError(
                    code="unexpected",
                    message="Unexpected error",
                ),
            )

    def test_passed_test_requires_steps(self):
        data = make_result(
            ExecutionStatus.PASSED
        ).model_dump()

        data["steps"] = []

        with self.assertRaises(ValidationError):
            TestExecutionResult.model_validate(data)

    def test_failed_test_requires_evidence(self):
        data = make_result(
            ExecutionStatus.FAILED
        ).model_dump()

        data["failure"] = None

        with self.assertRaises(ValidationError):
            TestExecutionResult.model_validate(data)

    def test_passed_test_rejects_failed_step(self):
        data = make_result(
            ExecutionStatus.PASSED
        ).model_dump()

        data["steps"] = [
            make_step(
                ExecutionStatus.FAILED
            ).model_dump()
        ]

        with self.assertRaises(ValidationError):
            TestExecutionResult.model_validate(data)

    def test_response_summary_consistency(self):
        result = make_result(
            ExecutionStatus.PASSED
        )

        with self.assertRaises(ValidationError):
            ExecuteTestsResponse(
                execution_id="execution-1",
                plan_id="plan-1",
                target_url=(
                    "http://127.0.0.1:5173/demo/fixed"
                ),
                summary=TestSuiteSummary(
                    total=1,
                    failed=1,
                ),
                results=[result],
                duration_ms=20,
            )

    def test_valid_execution_response(self):
        results = [
            make_result(
                ExecutionStatus.PASSED,
                "test-1",
            ),
            make_result(
                ExecutionStatus.FAILED,
                "test-2",
            ),
        ]

        response = ExecuteTestsResponse(
            execution_id="execution-1",
            plan_id="plan-1",
            target_url=(
                "http://127.0.0.1:5173/demo/fixed"
            ),
            summary=TestSuiteSummary.from_results(
                results
            ),
            results=results,
            duration_ms=40,
        )

        self.assertEqual(
            response.summary.passed,
            1,
        )

        self.assertEqual(
            response.summary.failed,
            1,
        )


if __name__ == "__main__":
    unittest.main()
