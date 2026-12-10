
from collections import Counter

from app.schemas.regression import (
    RegressionComparison,
    TestTransition,
    TransitionType,
)

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    ExecutionStatus,
)


def classify_transition(
    original: ExecutionStatus,
    regression: ExecutionStatus,
) -> TransitionType:

    transitions = {
        (
            ExecutionStatus.FAILED,
            ExecutionStatus.PASSED,
        ): "fixed",

        (
            ExecutionStatus.FAILED,
            ExecutionStatus.FAILED,
        ): "still_failing",

        (
            ExecutionStatus.PASSED,
            ExecutionStatus.FAILED,
        ): "regression",

        (
            ExecutionStatus.PASSED,
            ExecutionStatus.PASSED,
        ): "still_passing",
    }

    return transitions.get(
        (original, regression),
        "unresolved",
    )


def compare_executions(
    original: ExecuteTestsResponse,
    regression: ExecuteTestsResponse,
) -> RegressionComparison:

    if original.plan_id != regression.plan_id:
        raise ValueError(
            "Regression must reuse the original plan."
        )

    original_results = {
        result.test_id: result
        for result in original.results
    }

    regression_results = {
        result.test_id: result
        for result in regression.results
    }

    if (
        original_results.keys()
        != regression_results.keys()
    ):
        raise ValueError(
            "Regression test IDs do not match "
            "the original execution."
        )

    transitions = []

    for test_id, previous in original_results.items():

        current = regression_results[test_id]

        transitions.append(
            TestTransition(
                test_id=test_id,
                test_name=previous.name,
                original_status=previous.status,
                regression_status=current.status,
                classification=classify_transition(
                    previous.status,
                    current.status,
                ),
            )
        )

    counts = Counter(
        item.classification
        for item in transitions
    )

    return RegressionComparison(
        original_test_count=original.summary.total,

        original_passed=original.summary.passed,
        original_failed=original.summary.failed,

        regression_passed=regression.summary.passed,
        regression_failed=regression.summary.failed,

        fixed=counts["fixed"],
        newly_failed=counts["regression"],
        remaining_failures=counts["still_failing"],
        still_passing=counts["still_passing"],
        unresolved=counts["unresolved"],

        transitions=transitions,
    )
