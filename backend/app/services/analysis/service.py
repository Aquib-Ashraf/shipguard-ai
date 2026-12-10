
import asyncio
import logging
import time

from app.schemas.discovery import (
    DiscoveryResponse,
)

from app.schemas.test_execution import (
    ExecuteTestsResponse,
)

from app.schemas.failure_analysis import (
    FailureAnalysisResponse,
    GeneratedFailureAnalysis,
)

from app.services.ai.gemini_client import (
    GeminiClient,
    gemini_client,
)

from app.services.ai.errors import (
    AIPlanningError,
)

from app.services.analysis.context import (
    build_failure_context,
    get_confirmed_failures,
)

from app.services.analysis.prompts import (
    SYSTEM_INSTRUCTION,
    build_analysis_prompt,
    build_analysis_schema,
)


logger = logging.getLogger(__name__)


class FailureAnalyzer:

    def __init__(
        self,
        client: GeminiClient = gemini_client,
    ):
        self.client = client

    async def analyze(
        self,
        *,
        execution: ExecuteTestsResponse,
        discovery: DiscoveryResponse | None = None,
        requirements: str | None = None,
    ) -> FailureAnalysisResponse:

        started = time.monotonic()

        failures = get_confirmed_failures(
            execution
        )

        expected_ids = {
            test.test_id
            for test in failures
        }

        def elapsed_ms():
            return int(
                (time.monotonic() - started)
                * 1000
            )

        def unavailable(code, message):

            return FailureAnalysisResponse(
                status="unavailable",
                duration_ms=elapsed_ms(),
                eligible_failure_count=len(failures),
                error_code=code,
                message=message,
            )

        if not failures:

            return FailureAnalysisResponse(
                status="skipped",
                duration_ms=elapsed_ms(),
                message=(
                    "No confirmed assertion failures "
                    "require AI analysis."
                ),
            )

        try:

            context = build_failure_context(
                execution,
                discovery,
                requirements,
            )

            generation = await self.client.generate(
                prompt=build_analysis_prompt(
                    context
                ),
                system_instruction=(
                    SYSTEM_INSTRUCTION
                ),
                output_schema=(
                    build_analysis_schema()
                ),
            )

            generated = (
                GeneratedFailureAnalysis
                .model_validate_json(
                    generation.text
                )
            )

            actual_ids = {
                item.test_id
                for item in generated.analyses
            }

            if actual_ids != expected_ids:
                raise ValueError(
                    "Analysis test IDs do not match "
                    "confirmed failures"
                )

            analysis_by_id = {
                item.test_id: item
                for item in generated.analyses
            }

            ordered_analyses = [
                analysis_by_id[test.test_id]
                for test in failures
            ]

            return FailureAnalysisResponse(
                status="completed",
                model=generation.model,
                duration_ms=elapsed_ms(),
                eligible_failure_count=len(failures),
                analyses=ordered_analyses,
            )

        except asyncio.CancelledError:
            raise

        except AIPlanningError as exc:

            logger.warning(
                "Failure analysis unavailable: %s",
                exc.code,
            )

            return unavailable(
                exc.code,
                (
                    "AI failure analysis is unavailable. "
                    "Original browser results remain valid."
                ),
            )

        except Exception as exc:

            logger.warning(
                "Failure analysis rejected: %s",
                type(exc).__name__,
            )

            return unavailable(
                "analysis_failed",
                (
                    "AI failure analysis could not "
                    "be generated or validated. "
                    "Original browser results remain valid."
                ),
            )


failure_analyzer = FailureAnalyzer()
