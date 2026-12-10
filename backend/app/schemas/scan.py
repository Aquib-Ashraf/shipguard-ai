from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.schemas.discovery import DiscoveryResponse
from app.schemas.failure_analysis import FailureAnalysisResponse

from app.schemas.test_execution import (
    ExecuteTestsResponse,
)

from app.schemas.test_plan import MAX_TEST_CASES


ScanStatus = Literal[
    "completed",
    "partial",
    "error",
]

ScanStageName = Literal[
    "validation",
    "discovery",
    "planning",
    "execution",
]

ScanStageStatus = Literal[
    "completed",
    "partial",
    "error",
    "skipped",
]


SCAN_STAGE_ORDER = (
    "validation",
    "discovery",
    "planning",
    "execution",
)


class ScanModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
    )


class ScanRequest(ScanModel):

    url: str = Field(
        min_length=1,
        max_length=2048,
        strict=True,
        description="Authorized website URL",
    )

    requirements: str | None = Field(
        default=None,
        max_length=4000,
        strict=True,
        description="Expected website functionality",
    )

    @field_validator("requirements")
    @classmethod
    def normalize_requirements(cls, value):

        if value is None:
            return None

        return value.strip() or None


class ScanError(ScanModel):

    stage: ScanStageName

    code: str = Field(
        min_length=1,
        max_length=80,
    )

    message: str = Field(
        min_length=1,
        max_length=1000,
    )


class ScanStageResult(ScanModel):

    stage: ScanStageName

    status: ScanStageStatus

    duration_ms: int = Field(
        default=0,
        ge=0,
    )

    error: ScanError | None = None

    @model_validator(mode="after")
    def validate_stage(self):

        if self.status in ("error", "partial"):

            if self.error is None:
                raise ValueError(
                    "An unsuccessful stage requires an error"
                )

        elif self.error is not None:
            raise ValueError(
                "A completed or skipped stage cannot "
                "contain an error"
            )

        if (
            self.error is not None
            and self.error.stage != self.stage
        ):
            raise ValueError(
                "Stage error does not match its stage"
            )

        if (
            self.status == "partial"
            and self.stage != "execution"
        ):
            raise ValueError(
                "Only execution may be partially completed"
            )

        return self


class ScanTokenUsage(ScanModel):

    input_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    output_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    thinking_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    total_tokens: int | None = Field(
        default=None,
        ge=0,
    )


class ScanPlanningResult(ScanModel):

    source: Literal[
        "ai_generated",
        "deterministic_fallback",
    ] = "ai_generated"

    fallback_reason: Literal[
        "gemini_unavailable",
        "gemini_rate_limited",
        "gemini_timeout",
    ] | None = None

    plan_id: str

    plan_name: str

    model: str

    attempts: int = Field(
        ge=1,
        le=2,
    )

    generated_test_count: int = Field(
        ge=1,
        le=MAX_TEST_CASES,
    )

    duration_ms: int = Field(
        ge=0,
    )

    token_usage: ScanTokenUsage = Field(
        default_factory=ScanTokenUsage,
    )


class ScanResponse(ScanModel):

    scan_id: str

    status: ScanStatus

    target_url: str

    discovery: DiscoveryResponse | None = None

    planning: ScanPlanningResult | None = None

    execution: ExecuteTestsResponse | None = None

    analysis: FailureAnalysisResponse | None = None

    persisted: bool = False
    created_at: str | None = None
    plan_hash: str | None = None
    storage_warning: str | None = None



    stages: list[ScanStageResult] = Field(
        min_length=4,
        max_length=4,
    )

    duration_ms: int = Field(
        ge=0,
    )

    error: ScanError | None = None

    @model_validator(mode="after")
    def validate_scan(self):

        stage_names = tuple(
            item.stage for item in self.stages
        )

        if stage_names != SCAN_STAGE_ORDER:
            raise ValueError(
                "Scan stages must appear in the "
                "required execution order"
            )

        stage_map = {
            item.stage: item
            for item in self.stages
        }

        if self.status == "completed":

            if self.error is not None:
                raise ValueError(
                    "A completed scan cannot contain "
                    "a workflow error"
                )

            if any(
                item.status != "completed"
                for item in self.stages
            ):
                raise ValueError(
                    "All stages must complete"
                )

        elif self.status == "partial":

            if self.error is None:
                raise ValueError(
                    "A partial scan requires a reason"
                )

            if self.execution is None:
                raise ValueError(
                    "A partial scan requires execution results"
                )

            if (
                stage_map["execution"].status
                != "partial"
            ):
                raise ValueError(
                    "Execution stage must be partial"
                )

            if any(
                stage_map[name].status != "completed"
                for name in SCAN_STAGE_ORDER[:-1]
            ):
                raise ValueError(
                    "Earlier stages must complete"
                )

        else:

            if self.error is None:
                raise ValueError(
                    "An unsuccessful scan requires an error"
                )

            failed_stages = [
                item
                for item in self.stages
                if item.status == "error"
            ]

            if len(failed_stages) != 1:
                raise ValueError(
                    "An unsuccessful scan requires "
                    "exactly one failed stage"
                )

            failed_index = SCAN_STAGE_ORDER.index(
                failed_stages[0].stage
            )

            for index, item in enumerate(self.stages):

                if (
                    index < failed_index
                    and item.status != "completed"
                ):
                    raise ValueError(
                        "Earlier stages must complete"
                    )

                if (
                    index > failed_index
                    and item.status != "skipped"
                ):
                    raise ValueError(
                        "Later stages must be skipped"
                    )

        if self.error is not None:

            if (
                stage_map[self.error.stage].error
                != self.error
            ):
                raise ValueError(
                    "Scan error must match its stage error"
                )

        if stage_map["discovery"].status == "completed":

            if (
                self.discovery is None
                or self.discovery.status != "success"
            ):
                raise ValueError(
                    "Successful discovery is required"
                )

        if stage_map["planning"].status == "completed":

            if self.planning is None:
                raise ValueError(
                    "Planning metadata is required"
                )

        if stage_map["execution"].status in (
            "completed",
            "partial",
        ):

            if self.execution is None:
                raise ValueError(
                    "Execution results are required"
                )

        if self.discovery is not None:

            if (
                self.discovery.status == "success"
                and self.discovery.target_url
                != self.target_url
            ):
                raise ValueError(
                    "Discovery target mismatch"
                )

        if self.execution is not None:

            if self.planning is None:
                raise ValueError(
                    "Execution requires planning metadata"
                )

            if (
                self.execution.plan_id
                != self.planning.plan_id
            ):
                raise ValueError(
                    "Execution plan ID mismatch"
                )

            if (
                self.execution.target_url
                != self.target_url
            ):
                raise ValueError(
                    "Execution target mismatch"
                )

            if (
                self.execution.summary.total
                != self.planning.generated_test_count
            ):
                raise ValueError(
                    "Execution test count mismatch"
                )

            summary = self.execution.summary

            incomplete = (
                summary.invalid
                + summary.errors
                + summary.inconclusive
                + summary.skipped
            )

            if self.status == "completed":

                if incomplete or self.execution.error:
                    raise ValueError(
                        "Incomplete execution cannot be "
                        "classified as completed"
                    )

        return self
