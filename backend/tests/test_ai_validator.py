import json
import unittest

from app.schemas.test_plan import TestPlan

from app.services.ai.validator import (
    validate_generated_plan,
    GeneratedPlanValidationError,
    MAX_GENERATED_PLAN_LENGTH,
)


def make_valid_payload():
    return {
        "plan_id": "ai-validation-plan",
        "name": "AI validation plan",
        "description": "Validate generated test plans.",
        "tests": [
            {
                "test_id": "homepage-test",
                "name": "Homepage visibility",
                "description": "Check homepage visibility.",
                "expected_behavior": (
                    "[OBJECTIVE] Homepage is visible."
                ),
                "steps": [
                    {
                        "step_id": "step-1",
                        "description": "Verify homepage.",
                        "action": "assert_visible",
                        "selector": {
                            "strategy": "testid",
                            "value": "demo-shop",
                        },
                    }
                ],
            }
        ],
    }


class AIValidatorTests(unittest.TestCase):

    def validate(self, payload):
        return validate_generated_plan(
            json.dumps(payload)
        )

    def assert_invalid(self, payload):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            self.validate(payload)

    def test_valid_plan_accepted(self):
        plan = self.validate(make_valid_payload())

        self.assertIsInstance(plan, TestPlan)

        self.assertEqual(
            plan.plan_id,
            "ai-validation-plan",
        )

    def test_empty_response_rejected(self):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan("")

    def test_whitespace_response_rejected(self):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan("   ")

    def test_non_string_response_rejected(self):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan(None)

    def test_malformed_json_rejected(self):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan('{"invalid":')

    def test_markdown_response_rejected(self):
        raw = (
            "```json\n"
            + json.dumps(make_valid_payload())
            + "\n```"
        )

        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan(raw)

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan(
                '{"plan_id":"first","plan_id":"second"}'
            )

    def test_invalid_json_constant_rejected(self):
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant):
                with self.assertRaises(
                    GeneratedPlanValidationError
                ):
                    validate_generated_plan(
                        '{"value":' + constant + "}"
                    )

    def test_array_response_rejected(self):
        self.assert_invalid([])

    def test_null_response_rejected(self):
        self.assert_invalid(None)

    def test_oversized_response_rejected(self):
        raw = "x" * (
            MAX_GENERATED_PLAN_LENGTH + 1
        )

        with self.assertRaises(
            GeneratedPlanValidationError
        ):
            validate_generated_plan(raw)

    def test_missing_required_field_rejected(self):
        payload = make_valid_payload()

        del payload["plan_id"]

        self.assert_invalid(payload)

    def test_extra_plan_field_rejected(self):
        payload = make_valid_payload()

        payload["unexpected_field"] = True

        self.assert_invalid(payload)

    def test_unsupported_action_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["steps"][0][
            "action"
        ] = "evaluate"

        self.assert_invalid(payload)

    def test_missing_selector_rejected(self):
        payload = make_valid_payload()

        del payload["tests"][0]["steps"][0][
            "selector"
        ]

        self.assert_invalid(payload)

    def test_selector_index_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["steps"][0][
            "selector"
        ]["index"] = 0

        self.assert_invalid(payload)

    def test_absolute_navigation_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["steps"].insert(
            0,
            {
                "step_id": "navigate-1",
                "description": "Navigate externally.",
                "action": "navigate",
                "path": "https://example.com",
            },
        )

        self.assert_invalid(payload)

    def test_empty_test_suite_rejected(self):
        payload = make_valid_payload()

        payload["tests"] = []

        self.assert_invalid(payload)

    def test_empty_steps_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["steps"] = []

        self.assert_invalid(payload)

    def test_test_without_assertion_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["steps"] = [
            {
                "step_id": "step-1",
                "description": "Click a button.",
                "action": "click",
                "selector": {
                    "strategy": "testid",
                    "value": "example-button",
                },
            }
        ]

        self.assert_invalid(payload)

    def test_missing_classification_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["expected_behavior"] = (
            "Homepage is visible."
        )

        self.assert_invalid(payload)

    def test_unknown_classification_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["expected_behavior"] = (
            "[UNKNOWN] Homepage is visible."
        )

        self.assert_invalid(payload)

    def test_empty_classification_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["expected_behavior"] = (
            "[OBJECTIVE]"
        )

        self.assert_invalid(payload)

    def test_multiple_classifications_rejected(self):
        payload = make_valid_payload()

        payload["tests"][0]["expected_behavior"] = (
            "[OBJECTIVE] [INFERRED] Homepage is visible."
        )

        self.assert_invalid(payload)

    def test_all_supported_classifications_accepted(self):
        prefixes = (
            "[REQUIREMENT]",
            "[OBJECTIVE]",
            "[INFERRED]",
        )

        for prefix in prefixes:
            with self.subTest(prefix=prefix):
                payload = make_valid_payload()

                payload["tests"][0]["expected_behavior"] = (
                    f"{prefix} Homepage is visible."
                )

                plan = self.validate(payload)

                self.assertIsInstance(plan, TestPlan)

    def test_validation_feedback_available(self):
        payload = make_valid_payload()

        del payload["plan_id"]

        with self.assertRaises(
            GeneratedPlanValidationError
        ) as context:
            self.validate(payload)

        self.assertIn(
            "plan_id",
            context.exception.feedback,
        )

    def test_validation_feedback_bounded(self):
        error = GeneratedPlanValidationError(
            "x" * 10000
        )

        self.assertLessEqual(
            len(error.feedback),
            2000,
        )

    def test_validation_feedback_excludes_input_value(self):
        payload = make_valid_payload()

        sensitive_value = "private-test-value-123"

        payload["tests"][0]["steps"][0][
            "action"
        ] = sensitive_value

        with self.assertRaises(
            GeneratedPlanValidationError
        ) as context:
            self.validate(payload)

        self.assertNotIn(
            sensitive_value,
            context.exception.feedback,
        )


if __name__ == "__main__":
    unittest.main()