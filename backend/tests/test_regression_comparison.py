
import unittest

from itertools import product

from app.schemas.test_execution import (
    ExecutionStatus,
)

from app.services.regression.comparison import (
    classify_transition,
)


class RegressionComparisonTests(
    unittest.TestCase
):

    def test_fixed(self):

        self.assertEqual(
            classify_transition(
                ExecutionStatus.FAILED,
                ExecutionStatus.PASSED,
            ),
            "fixed",
        )

    def test_still_failing(self):

        self.assertEqual(
            classify_transition(
                ExecutionStatus.FAILED,
                ExecutionStatus.FAILED,
            ),
            "still_failing",
        )

    def test_regression(self):

        self.assertEqual(
            classify_transition(
                ExecutionStatus.PASSED,
                ExecutionStatus.FAILED,
            ),
            "regression",
        )

    def test_still_passing(self):

        self.assertEqual(
            classify_transition(
                ExecutionStatus.PASSED,
                ExecutionStatus.PASSED,
            ),
            "still_passing",
        )

    def test_incomplete_outcomes(self):

        conclusive = {
            ExecutionStatus.PASSED,
            ExecutionStatus.FAILED,
        }

        for original, regression in product(
            ExecutionStatus,
            repeat=2,
        ):

            if (
                original in conclusive
                and regression in conclusive
            ):
                continue

            with self.subTest(
                original=original,
                regression=regression,
            ):

                self.assertEqual(
                    classify_transition(
                        original,
                        regression,
                    ),
                    "unresolved",
                )


if __name__ == "__main__":
    unittest.main()
