
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.test_execution import ExecutionStatus


TransitionType = Literal[
    "fixed",
    "still_failing",
    "regression",
    "still_passing",
    "unresolved",
]


class RegressionModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RegressionRequest(RegressionModel):
    original_scan_id: str = Field(
        pattern=r"^[a-f0-9]{32}$"
    )

    url: str = Field(
        min_length=1,
        max_length=2048,
        strict=True,
    )


class TestTransition(RegressionModel):
    test_id: str
    test_name: str

    original_status: ExecutionStatus
    regression_status: ExecutionStatus

    classification: TransitionType


class RegressionComparison(RegressionModel):
    original_test_count: int = Field(ge=0)

    original_passed: int = Field(ge=0)
    original_failed: int = Field(ge=0)

    regression_passed: int = Field(ge=0)
    regression_failed: int = Field(ge=0)

    fixed: int = Field(ge=0)
    newly_failed: int = Field(ge=0)
    remaining_failures: int = Field(ge=0)
    still_passing: int = Field(ge=0)
    unresolved: int = Field(ge=0)

    transitions: list[TestTransition]
