import json
import unittest

from app.schemas.test_plan import (
    MAX_TEST_CASES,
    MAX_TEST_STEPS,
)

from app.services.ai.prompts import (
    PLANNING_STRATEGY,
    SYSTEM_INSTRUCTION,
    ACTION_CONTRACT,
    MAX_PROMPT_BYTES,
    build_planning_prompt,
)


def sample_context():
    return {
        "context_version": "1.0",
        "requirements_provided": True,
        "user_requirements": (
            "Users should be able to submit valid "
            "information and reject invalid information."
        ),
        "website_data_trust": "untrusted",
        "website_data": {
            "page_title": "Example Application",
            "elements": [],
            "links": [],
        },
        "discovery_truncated": False,
        "context_truncated": False,
    }


class PlanningStrategyTests(unittest.TestCase):

    def test_strategy_included_in_prompt(self):
        payload = json.loads(
            build_planning_prompt(sample_context())
        )

        self.assertEqual(
            payload["planning_strategy"],
            PLANNING_STRATEGY,
        )

    def test_distinct_functional_areas_prioritized(self):
        policy = PLANNING_STRATEGY["coverage_policy"]

        self.assertTrue(
            policy["prioritize_distinct_functional_areas"]
        )

    def test_explicit_requirements_prioritized(self):
        priorities = PLANNING_STRATEGY["priority_order"]

        self.assertEqual(
            priorities[0]["category"],
            "explicit_functional_requirements",
        )

    def test_priority_order_is_consistent(self):
        priorities = PLANNING_STRATEGY["priority_order"]

        numbers = [
            item["priority"]
            for item in priorities
        ]

        self.assertEqual(
            numbers,
            list(range(1, len(numbers) + 1)),
        )

    def test_negative_scenarios_prioritized(self):
        categories = [
            item["category"]
            for item in PLANNING_STRATEGY["priority_order"]
        ]

        self.assertLess(
            categories.index("negative_scenarios"),
            categories.index("additional_variations"),
        )

    def test_state_changes_and_calculations_supported(self):
        categories = [
            item["category"]
            for item in PLANNING_STRATEGY["priority_order"]
        ]

        self.assertIn(
            "state_changes_and_calculations",
            categories,
        )

    def test_budget_matches_executor_limits(self):
        budget = PLANNING_STRATEGY["test_budget"]

        self.assertEqual(
            budget["maximum"],
            MAX_TEST_CASES,
        )

        self.assertEqual(
            budget["maximum_steps_per_test"],
            MAX_TEST_STEPS,
        )

    def test_outcome_assertions_required(self):
        policy = PLANNING_STRATEGY["outcome_policy"]

        self.assertTrue(
            policy["assert_after_relevant_interaction"]
        )

        self.assertTrue(
            policy["setup_assertions_alone_are_insufficient"]
        )

    def test_invented_selectors_disallowed(self):
        self.assertTrue(
            PLANNING_STRATEGY["outcome_policy"][
                "do_not_invent_selectors"
            ]
        )

    def test_strategy_is_website_independent(self):
        strategy = json.dumps(PLANNING_STRATEGY)

        for forbidden in (
            "DemoShop",
            "/demo/buggy",
            "/demo/fixed",
            "Headphones",
            "Demo123!",
        ):
            self.assertNotIn(forbidden, strategy)

    def test_execution_contract_preserved(self):
        payload = json.loads(
            build_planning_prompt(sample_context())
        )

        self.assertEqual(
            payload["execution_contract"][
                "action_parameters"
            ],
            ACTION_CONTRACT,
        )

    def test_requirements_preserved(self):
        context = sample_context()

        payload = json.loads(
            build_planning_prompt(context)
        )

        self.assertEqual(
            payload["planning_context"],
            context,
        )

    def test_prompt_remains_bounded(self):
        prompt = build_planning_prompt(
            sample_context()
        )

        self.assertLessEqual(
            len(prompt.encode("utf-8")),
            MAX_PROMPT_BYTES,
        )

    def test_previous_prompt_improvements_preserved(self):
        for section in (
            "FUNCTIONAL COVERAGE STRATEGY",
            "OUTCOME-BASED ASSERTIONS",
            "FINAL COVERAGE REVIEW",
        ):
            self.assertIn(
                section,
                SYSTEM_INSTRUCTION,
            )


if __name__ == "__main__":
    unittest.main()
