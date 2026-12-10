import json

from pydantic import ValidationError

from app.schemas.test_plan import TestPlan
from app.services.ai.quality import find_outcome_issues
from app.services.ai.errors import TestPlanValidationError


MAX_GENERATED_PLAN_LENGTH = 250_000
MAX_VALIDATION_ISSUES = 15

EXPECTED_BEHAVIOR_PREFIXES = (
    "[REQUIREMENT]",
    "[OBJECTIVE]",
    "[INFERRED]",
)


class GeneratedPlanValidationError(TestPlanValidationError):
    def __init__(self, feedback: str):
        super().__init__()
        self.feedback = feedback[:2000]


def reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")

        result[key] = value

    return result


def reject_invalid_constant(value):
    raise ValueError("Invalid JSON constant")


def build_validation_feedback(
    error: ValidationError,
) -> str:

    issues = []

    for item in error.errors(
        include_input=False,
        include_context=False,
        include_url=False,
    )[:MAX_VALIDATION_ISSUES]:

        location = ".".join(
            str(part)
            for part in item["loc"]
        )

        error_type = item["type"]

        issues.append(
            f"{location}: {error_type}"
        )

    return (
        "Correct the following schema violations: "
        + "; ".join(issues)
    )[:2000]


def validate_expected_behaviors(
    plan: TestPlan,
) -> None:

    for index, test in enumerate(plan.tests):

        behavior = test.expected_behavior

        matching_prefix = next(
            (
                prefix
                for prefix in EXPECTED_BEHAVIOR_PREFIXES
                if behavior.startswith(prefix)
            ),
            None,
        )

        if matching_prefix is None:
            raise GeneratedPlanValidationError(
                f"Test at index {index} must classify "
                "expected_behavior using [REQUIREMENT], "
                "[OBJECTIVE], or [INFERRED]."
            )

        remaining = behavior[
            len(matching_prefix):
        ].strip()

        if not remaining:
            raise GeneratedPlanValidationError(
                f"Test at index {index} must include "
                "a meaningful expected behavior."
            )

        if remaining.startswith(
            EXPECTED_BEHAVIOR_PREFIXES
        ):
            raise GeneratedPlanValidationError(
                f"Test at index {index} must use "
                "exactly one classification prefix."
            )


def validate_generated_plan(
    raw_response: str,
) -> TestPlan:

    if (
        not isinstance(raw_response, str)
        or not raw_response.strip()
        or len(raw_response) > MAX_GENERATED_PLAN_LENGTH
    ):
        raise GeneratedPlanValidationError(
            "Return a non-empty JSON test plan "
            "within the response size limit."
        )

    try:
        payload = json.loads(
            raw_response,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_invalid_constant,
        )

    except (ValueError, RecursionError):
        raise GeneratedPlanValidationError(
            "Return one valid JSON object without "
            "Markdown, duplicate keys or invalid constants."
        ) from None

    if not isinstance(payload, dict):
        raise GeneratedPlanValidationError(
            "The generated test plan must be a JSON object."
        )

    try:
        plan = TestPlan.model_validate(payload)

    except ValidationError as error:
        raise GeneratedPlanValidationError(
            build_validation_feedback(error)
        ) from None

    validate_expected_behaviors(plan)

    outcome_issues = find_outcome_issues(plan)

    if outcome_issues:
        raise GeneratedPlanValidationError(
            " ".join(outcome_issues)
        )

    return plan