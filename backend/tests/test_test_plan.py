import copy
import unittest

from pydantic import ValidationError

from app.schemas.test_plan import (
    BrowserSelector,
    ExecuteTestsRequest,
    TestPlan,
)


def make_selector():
    return {
        "strategy": "testid",
        "value": "login-button",
    }


def make_step(
    action="assert_visible",
    step_id="step-1",
    **kwargs,
):
    return {
        "step_id": step_id,
        "description": "Verify browser behavior",
        "action": action,
        **kwargs,
    }


def make_case():
    return {
        "test_id": "test-1",
        "name": "Homepage verification",
        "description": "Inspect the initial page",
        "expected_behavior": "Login is available",
        "steps": [
            make_step(
                selector=make_selector(),
            )
        ],
    }


def make_plan():
    return {
        "plan_id": "verification-plan",
        "name": "Development verification",
        "description": "Verify storefront behavior",
        "tests": [make_case()],
    }


class TestPlanValidationTests(unittest.TestCase):

    def test_valid_plan(self):
        plan = TestPlan.model_validate(
            make_plan()
        )

        self.assertEqual(len(plan.tests), 1)

        self.assertEqual(
            plan.tests[0].steps[0].action,
            "assert_visible",
        )

    def test_valid_execution_request(self):
        request = ExecuteTestsRequest.model_validate({
            "url": (
                "http://127.0.0.1:5173/demo/fixed"
            ),
            "plan": make_plan(),
        })

        self.assertEqual(
            request.plan.plan_id,
            "verification-plan",
        )

    def test_all_supported_actions(self):
        actions = [
            ("navigate", {"path": "."}),

            ("click", {
                "selector": make_selector(),
            }),

            ("fill", {
                "selector": make_selector(),
                "value": "",
            }),

            ("assert_visible", {
                "selector": make_selector(),
            }),

            ("assert_hidden", {
                "selector": make_selector(),
            }),

            ("assert_text", {
                "selector": make_selector(),
                "expected": "Login",
            }),

            ("assert_count", {
                "selector": make_selector(),
                "expected": 1,
            }),

            ("assert_value", {
                "selector": make_selector(),
                "expected": "",
            }),

            ("assert_url", {
                "expected": ".",
            }),

            ("assert_http_status", {
                "expected": 200,
            }),
        ]

        plan = make_plan()

        plan["tests"][0]["steps"] = [
            make_step(
                action=action,
                step_id=f"step-{index}",
                **parameters,
            )
            for index, (action, parameters)
            in enumerate(actions, start=1)
        ]

        result = TestPlan.model_validate(plan)

        self.assertEqual(
            len(result.tests[0].steps),
            10,
        )

    def test_unsupported_action(self):
        plan = make_plan()

        plan["tests"][0]["steps"][0][
            "action"
        ] = "evaluate"

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_fill_requires_value(self):
        plan = make_plan()

        plan["tests"][0]["steps"].insert(
            0,
            make_step(
                action="fill",
                step_id="fill-1",
                selector=make_selector(),
            ),
        )

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_click_requires_selector(self):
        plan = make_plan()

        plan["tests"][0]["steps"].insert(
            0,
            make_step(
                action="click",
                step_id="click-1",
            ),
        )

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_unexpected_parameters_rejected(self):
        plan = make_plan()

        plan["tests"][0]["steps"][0][
            "script"
        ] = "console.log('unexpected')"

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_duplicate_test_ids(self):
        plan = make_plan()

        plan["tests"].append(make_case())

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_duplicate_step_ids(self):
        plan = make_plan()

        plan["tests"][0]["steps"].append(
            copy.deepcopy(
                plan["tests"][0]["steps"][0]
            )
        )

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_empty_suite(self):
        plan = make_plan()
        plan["tests"] = []

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_empty_steps(self):
        plan = make_plan()
        plan["tests"][0]["steps"] = []

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_maximum_suite_size(self):
        plan = make_plan()

        plan["tests"] = [
            {
                **make_case(),
                "test_id": f"test-{index}",
            }
            for index in range(10)
        ]

        self.assertEqual(
            len(TestPlan.model_validate(plan).tests),
            10,
        )

        plan["tests"].append({
            **make_case(),
            "test_id": "test-overflow",
        })

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_maximum_step_count(self):
        plan = make_plan()

        plan["tests"][0]["steps"] = [
            make_step(
                step_id=f"step-{index}",
                selector=make_selector(),
            )
            for index in range(15)
        ]

        result = TestPlan.model_validate(plan)

        self.assertEqual(
            len(result.tests[0].steps),
            15,
        )

        plan["tests"][0]["steps"].append(
            make_step(
                step_id="overflow",
                selector=make_selector(),
            )
        )

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_assertion_required(self):
        plan = make_plan()

        plan["tests"][0]["steps"] = [
            make_step(
                action="click",
                selector=make_selector(),
            )
        ]

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_negative_count_rejected(self):
        plan = make_plan()

        plan["tests"][0]["steps"] = [
            make_step(
                action="assert_count",
                selector=make_selector(),
                expected=-1,
            )
        ]

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_string_count_rejected(self):
        plan = make_plan()

        plan["tests"][0]["steps"] = [
            make_step(
                action="assert_count",
                selector=make_selector(),
                expected="1",
            )
        ]

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)

    def test_invalid_http_status(self):
        for status in (99, 600, "200", True):
            with self.subTest(status=status):
                plan = make_plan()

                plan["tests"][0]["steps"] = [
                    make_step(
                        action="assert_http_status",
                        expected=status,
                    )
                ]

                with self.assertRaises(
                    ValidationError
                ):
                    TestPlan.model_validate(plan)

    def test_absolute_navigation_rejected(self):
        paths = [
            "https://example.com",
            "//example.com/path",
            "file:///etc/passwd",
            "javascript:alert(1)",
            "data:text/html,hello",
            "../outside",
            "/demo/../outside",
            "/%2e%2e/outside",
            "/demo/fixed?token=secret",
            "/demo/fixed#fragment",
            "\\\\example.com",
        ]

        for path in paths:
            with self.subTest(path=path):
                plan = make_plan()

                plan["tests"][0]["steps"].insert(
                    0,
                    make_step(
                        action="navigate",
                        step_id="navigate-1",
                        path=path,
                    ),
                )

                with self.assertRaises(
                    ValidationError
                ):
                    TestPlan.model_validate(plan)

    def test_relative_navigation_allowed(self):
        for path in (".", "about", "/demo/fixed"):
            with self.subTest(path=path):
                plan = make_plan()

                plan["tests"][0]["steps"].insert(
                    0,
                    make_step(
                        action="navigate",
                        step_id="navigate-1",
                        path=path,
                    ),
                )

                TestPlan.model_validate(plan)

    def test_scoped_selector(self):
        selector = BrowserSelector.model_validate({
            "strategy": "testid",
            "value": "increase-quantity",
            "scope": {
                "strategy": "css",
                "value": (
                    "[data-testid='cart-item']"
                    "[data-product-id='headphones']"
                ),
            },
        })

        self.assertIsNotNone(selector.scope)

    def test_unsupported_selector_strategy(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                "strategy": "xpath",
                "value": "//button",
            })

    def test_positional_index_rejected(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                **make_selector(),
                "index": 0,
            })

    def test_untrusted_verified_flag_rejected(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                **make_selector(),
                "verified": True,
            })

    def test_invalid_accessibility_role(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                "strategy": "role",
                "value": "unknown-role",
            })

    def test_empty_selector_rejected(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                "strategy": "testid",
                "value": " ",
            })

    def test_selector_length_limit(self):
        with self.assertRaises(ValidationError):
            BrowserSelector.model_validate({
                "strategy": "testid",
                "value": "a" * 301,
            })

    def test_unsupported_css_syntax(self):
        for value in (
            "xpath=//button",
            "//button",
            "button >> text=Login",
            "button:nth-child(2)",
        ):
            with self.subTest(value=value):
                with self.assertRaises(
                    ValidationError
                ):
                    BrowserSelector.model_validate({
                        "strategy": "css",
                        "value": value,
                    })

    def test_fill_value_length_limit(self):
        plan = make_plan()

        plan["tests"][0]["steps"].insert(
            0,
            make_step(
                action="fill",
                step_id="fill-1",
                selector=make_selector(),
                value="x" * 2001,
            ),
        )

        with self.assertRaises(ValidationError):
            TestPlan.model_validate(plan)


if __name__ == "__main__":
    unittest.main()
