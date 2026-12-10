import json
import unittest

from app.schemas.test_plan import TestPlan

from app.services.ai.quality import (
    find_outcome_issues,
)

from app.services.ai.validator import (
    GeneratedPlanValidationError,
    validate_generated_plan,
)


def make_step(action, step_id, **fields):
    return {
        "step_id": step_id,
        "description": f"Perform {action}",
        "action": action,
        **fields,
    }


def selector(value="example-control"):
    return {
        "strategy": "testid",
        "value": value,
    }


def visible(step_id="step-1"):
    return make_step(
        "assert_visible",
        step_id,
        selector=selector(),
    )


def click(step_id="step-2"):
    return make_step(
        "click",
        step_id,
        selector=selector(),
    )


def fill(step_id="step-1"):
    return make_step(
        "fill",
        step_id,
        selector=selector("example-input"),
        value="example",
    )


def assert_value(step_id="step-2"):
    return make_step(
        "assert_value",
        step_id,
        selector=selector("example-input"),
        expected="example",
    )


def make_payload(steps):
    return {
        "plan_id": "quality-plan",
        "name": "Example application tests",
        "description": "Verify application behavior.",
        "tests": [
            {
                "test_id": "test-1",
                "name": "Example functional test",
                "description": "Verify an interaction.",
                "expected_behavior": (
                    "[OBJECTIVE] Verify observable behavior."
                ),
                "steps": steps,
            }
        ],
    }


class AIQualityTests(unittest.TestCase):

    def check_steps(self, steps):
        plan = TestPlan.model_validate(
            make_payload(steps)
        )
        return find_outcome_issues(plan)

    def test_assertion_only_allowed(self):
        self.assertEqual(
            self.check_steps([visible()]),
            [],
        )

    def test_click_then_assertion_allowed(self):
        self.assertEqual(
            self.check_steps([
                click("step-1"),
                visible("step-2"),
            ]),
            [],
        )

    def test_assertion_then_click_rejected(self):
        issues = self.check_steps([
            visible(),
            click(),
        ])

        self.assertEqual(len(issues), 1)

    def test_input_value_check_allowed(self):
        self.assertEqual(
            self.check_steps([
                fill(),
                assert_value(),
            ]),
            [],
        )

    def test_setup_assertion_only_rejected(self):
        issues = self.check_steps([
            fill(),
            assert_value(),
            click("step-3"),
        ])

        self.assertEqual(len(issues), 1)

    def test_form_outcome_assertion_allowed(self):
        self.assertEqual(
            self.check_steps([
                fill(),
                click("step-2"),
                visible("step-3"),
            ]),
            [],
        )

    def test_navigation_outcome_allowed(self):
        self.assertEqual(
            self.check_steps([
                click("step-1"),
                make_step(
                    "assert_http_status",
                    "step-2",
                    expected=200,
                ),
            ]),
            [],
        )

    def test_calculation_outcome_allowed(self):
        self.assertEqual(
            self.check_steps([
                click("step-1"),
                make_step(
                    "assert_text",
                    "step-2",
                    selector=selector("calculated-output"),
                    expected="100",
                    match="exact",
                ),
            ]),
            [],
        )

    def test_multiple_interactions_require_final_assertion(self):
        issues = self.check_steps([
            click("step-1"),
            visible("step-2"),
            click("step-3"),
        ])

        self.assertEqual(len(issues), 1)

    def test_final_assertion_after_multiple_interactions(self):
        self.assertEqual(
            self.check_steps([
                click("step-1"),
                visible("step-2"),
                click("step-3"),
                visible("step-4"),
            ]),
            [],
        )

    def test_generated_plan_validator_rejects_weak_plan(self):
        payload = make_payload([
            visible(),
            click(),
        ])

        with self.assertRaises(
            GeneratedPlanValidationError
        ) as caught:
            validate_generated_plan(
                json.dumps(payload)
            )

        self.assertIn(
            "outcome assertion",
            caught.exception.feedback,
        )

    def test_generated_plan_validator_accepts_valid_plan(self):
        payload = make_payload([
            click("step-1"),
            visible("step-2"),
        ])

        plan = validate_generated_plan(
            json.dumps(payload)
        )

        self.assertEqual(
            plan.plan_id,
            "quality-plan",
        )


if __name__ == "__main__":
    unittest.main()
