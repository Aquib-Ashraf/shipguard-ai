from app.schemas.test_plan import TestPlan


def find_outcome_issues(plan: TestPlan) -> list[str]:
    """
    Identify interactive tests that do not verify
    any outcome after their final interaction.

    This is a structural quality check, not proof
    of semantic correctness or complete coverage.
    """

    issues = []

    for index, test in enumerate(plan.tests):

        actions = [
            step.action
            for step in test.steps
        ]

        interaction_positions = [
            position
            for position, action in enumerate(actions)
            if not action.startswith("assert_")
        ]

        # Pure assertion tests are legitimate.
        if not interaction_positions:
            continue

        last_interaction = max(interaction_positions)

        has_outcome_assertion = any(
            action.startswith("assert_")
            for action in actions[last_interaction + 1:]
        )

        if not has_outcome_assertion:
            issues.append(
                f"Test at index {index} must include "
                "an outcome assertion after its final "
                "browser interaction. Setup assertions "
                "alone are insufficient."
            )

    return issues
