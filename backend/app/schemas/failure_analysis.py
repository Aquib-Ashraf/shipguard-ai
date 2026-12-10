
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class AnalysisModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )


class BugAnalysis(AnalysisModel):

    test_id: str = Field(
        min_length=1,
        max_length=64,
    )

    bug_title: str = Field(
        min_length=1,
        max_length=200,
    )

    category: Literal[
        "authentication",
        "validation",
        "search",
        "calculation",
        "navigation",
        "functional",
        "ui",
        "other",
    ]

    assessment: Literal[
        "likely_application_defect",
        "likely_test_issue",
        "uncertain",
    ]

    severity: Literal[
        "critical",
        "high",
        "medium",
        "low",
    ]

    observed_behavior: str = Field(
        min_length=1,
        max_length=1500,
    )

    failure_explanation: str = Field(
        min_length=1,
        max_length=1500,
    )

    possible_root_cause: str = Field(
        min_length=1,
        max_length=1500,
    )

    suggested_fix: str = Field(
        min_length=1,
        max_length=2000,
    )

    reproduction_steps: list[str] = Field(
        min_length=1,
        max_length=15,
    )

    limitations: str = Field(
        min_length=1,
        max_length=1500,
    )


class GeneratedFailureAnalysis(AnalysisModel):

    analyses: list[BugAnalysis] = Field(
        min_length=1,
        max_length=10,
    )

    @model_validator(mode="after")
    def validate_unique_ids(self):

        ids = [
            item.test_id
            for item in self.analyses
        ]

        if len(ids) != len(set(ids)):
            raise ValueError(
                "Duplicate analysis test IDs"
            )

        return self


class FailureAnalysisResponse(AnalysisModel):

    status: Literal[
        "completed",
        "skipped",
        "unavailable",
    ]

    model: str | None = None

    duration_ms: int = Field(
        default=0,
        ge=0,
    )

    eligible_failure_count: int = Field(
        default=0,
        ge=0,
        le=10,
    )

    analyses: list[BugAnalysis] = Field(
        default_factory=list,
        max_length=10,
    )

    error_code: str | None = None

    message: str | None = None

    @model_validator(mode="after")
    def validate_response(self):

        if self.status == "completed":

            if (
                not self.model
                or not self.analyses
                or self.error_code is not None
                or len(self.analyses)
                != self.eligible_failure_count
            ):
                raise ValueError(
                    "Invalid completed analysis"
                )

            ids = [
                item.test_id
                for item in self.analyses
            ]

            if len(ids) != len(set(ids)):
                raise ValueError(
                    "Duplicate analysis test IDs"
                )

        elif self.analyses:
            raise ValueError(
                "Unsuccessful analysis cannot "
                "contain generated explanations"
            )

        if self.status == "skipped":

            if (
                self.eligible_failure_count != 0
                or self.error_code is not None
            ):
                raise ValueError(
                    "Invalid skipped analysis"
                )

        if self.status == "unavailable":

            if not self.error_code:
                raise ValueError(
                    "Unavailable analysis requires "
                    "an error code"
                )

        return self
