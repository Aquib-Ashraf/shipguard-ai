import asyncio
import time

from collections.abc import Mapping
from dataclasses import dataclass, fields

from pydantic import BaseModel

from app.core.gemini_config import gemini_settings
from app.schemas.test_plan import TestPlan

from app.services.ai.context_builder import (
    build_discovery_context,
)

from app.services.ai.prompts import (
    SYSTEM_INSTRUCTION,
    build_planning_prompt,
)

from app.services.ai.output_schema import (
    build_output_schema,
)

from app.services.ai.gemini_client import (
    GeminiClient,
    TokenUsage,
    gemini_client,
)

from app.services.ai.errors import (
    AIPlanningError,
    GeminiInvalidResponseError,
    GeminiTimeoutError,
    TestPlanValidationError,
)

from app.services.ai.validator import (
    GeneratedPlanValidationError,
    validate_generated_plan,
)

from app.services.testing.errors import (
    InvalidTestError,
)

from app.services.testing.navigation import (
    validate_test_target,
    resolve_navigation_url,
)


MAX_GENERATION_ATTEMPTS = 2


@dataclass(frozen=True)
class PlanningResult:
    plan: TestPlan
    model: str
    attempts: int
    duration_ms: int
    token_usage: TokenUsage

    @property
    def generated_test_count(self) -> int:
        return len(self.plan.tests)


def combine_token_usage(
    usages: list[TokenUsage],
) -> TokenUsage:

    totals = {}

    for field in fields(TokenUsage):

        values = [
            getattr(usage, field.name)
            for usage in usages
        ]

        totals[field.name] = (
            sum(values)
            if values and all(
                value is not None
                for value in values
            )
            else None
        )

    return TokenUsage(**totals)


def validate_plan_navigation(
    plan: TestPlan,
    target_url: str,
) -> None:

    for test in plan.tests:

        for step in test.steps:

            from app.services.targets.execution_policy import (
                validate_external_step,
            )

            try:
                validate_external_step(target_url, step)
            except InvalidTestError:
                raise GeneratedPlanValidationError(
                    "A generated action is outside the "
                    "authorized target interaction policy."
                ) from None

            destination = None

            if step.action == "navigate":
                destination = step.path

            elif step.action == "assert_url":
                destination = step.expected

            if destination is None:
                continue

            try:
                resolve_navigation_url(
                    target_url,
                    destination,
                )

            except InvalidTestError:
                raise GeneratedPlanValidationError(
                    "A navigation or URL assertion "
                    "uses an unauthorized destination. "
                    "Use an authorized target-independent "
                    "path or interact with a discovered "
                    "navigation link."
                ) from None


def validate_expectation_basis(
    plan: TestPlan,
    expected_functionality: str | None,
) -> None:

    has_requirements = bool(
        expected_functionality
        and expected_functionality.strip()
    )

    if has_requirements:
        return

    for test in plan.tests:

        if test.expected_behavior.startswith(
            "[REQUIREMENT]"
        ):
            raise GeneratedPlanValidationError(
                "No functional requirements were supplied. "
                "Use OBJECTIVE or INFERRED classifications "
                "instead of REQUIREMENT."
            )


class AIPlanner:

    def __init__(
        self,
        client: GeminiClient = gemini_client,
    ):
        self.client = client

    async def generate_plan(
        self,
        *,
        target_url: str,
        discovery: BaseModel | Mapping,
        expected_functionality: str | None = None,
    ) -> PlanningResult:

        started = time.perf_counter()

        try:
            target_url = validate_test_target(
                target_url
            )

        except InvalidTestError:
            raise AIPlanningError(
                code="unauthorized_target",
                message="The scan target is not authorized.",
                http_status=400,
            ) from None

        try:
            context = build_discovery_context(
                discovery,
                expected_functionality,
            )

            output_schema = build_output_schema()

        except (ValueError, TypeError):
            raise AIPlanningError(
                code="invalid_planning_context",
                message=(
                    "Website discovery data could not "
                    "be prepared for AI planning."
                ),
                http_status=422,
            ) from None

        feedback = None
        usages = []

        planning_timeout = (
            MAX_GENERATION_ATTEMPTS
            * gemini_settings.gemini_timeout_ms
            / 1000
            + 5
        )

        try:
            async with asyncio.timeout(
                planning_timeout
            ):

                for attempt in range(
                    1,
                    MAX_GENERATION_ATTEMPTS + 1,
                ):

                    prompt = build_planning_prompt(
                        context,
                        validation_feedback=feedback,
                    )

                    try:
                        generation = await (
                            self.client.generate(
                                prompt=prompt,
                                system_instruction=(
                                    SYSTEM_INSTRUCTION
                                ),
                                output_schema=output_schema,
                            )
                        )

                    except GeminiInvalidResponseError:

                        # Usage is unavailable for this response.
                        usages.append(TokenUsage())

                        feedback = (
                            "The previous response was empty, "
                            "invalid or incomplete. Return one "
                            "complete structured JSON test plan."
                        )

                        if attempt == MAX_GENERATION_ATTEMPTS:
                            raise TestPlanValidationError() from None

                        continue

                    usages.append(
                        generation.token_usage
                    )

                    try:
                        plan = validate_generated_plan(
                            generation.text
                        )

                        validate_plan_navigation(
                            plan,
                            target_url,
                        )

                        validate_expectation_basis(
                            plan,
                            expected_functionality,
                        )

                    except GeneratedPlanValidationError as exc:

                        feedback = exc.feedback[:2000]

                        if attempt == MAX_GENERATION_ATTEMPTS:
                            raise TestPlanValidationError() from None

                        continue

                    return PlanningResult(
                        plan=plan,
                        model=generation.model,
                        attempts=attempt,
                        duration_ms=int(
                            (
                                time.perf_counter()
                                - started
                            ) * 1000
                        ),
                        token_usage=combine_token_usage(
                            usages
                        ),
                    )

        except TimeoutError:
            raise GeminiTimeoutError() from None

        raise TestPlanValidationError()


ai_planner = AIPlanner()