from enum import Enum
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.schemas.test_plan import (
    ActionType,
    BrowserSelector,
    MAX_TEST_CASES,
    MAX_TEST_STEPS,
)


class ExecutionStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    INVALID_TEST = "INVALID_TEST"
    ERROR = "ERROR"
    INCONCLUSIVE = "INCONCLUSIVE"
    SKIPPED = "SKIPPED"


class ExecutionModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
    )


EvidenceValue = str | int | bool | None

Duration = Annotated[
    int,
    Field(ge=0),
]

Count = Annotated[
    int,
    Field(ge=0, le=MAX_TEST_CASES),
]

EvidenceText = Annotated[
    str,
    Field(max_length=2000),
]


class ExecutionError(ExecutionModel):
    code: Annotated[
        str,
        Field(min_length=1, max_length=80),
    ]

    message: EvidenceText


class NetworkError(ExecutionModel):
    url: Annotated[
        str,
        Field(max_length=2048),
    ]

    method: Annotated[
        str,
        Field(max_length=16),
    ]

    resource_type: Annotated[
        str,
        Field(max_length=40),
    ] | None = None

    status: Annotated[
        int,
        Field(ge=100, le=599),
    ] | None = None

    reason: EvidenceText | None = None

    blocked_by_policy: bool = False


class StepExecutionResult(ExecutionModel):
    step_id: str

    action: ActionType

    description: str

    status: ExecutionStatus

    selector: BrowserSelector | None = None

    expected: EvidenceValue = None

    actual: EvidenceValue = None

    page_url: str | None = None

    duration_ms: Duration = 0

    error: ExecutionError | None = None

    @model_validator(mode="after")
    def validate_error(self):
        if (
            self.status == ExecutionStatus.PASSED
            and self.error is not None
        ):
            raise ValueError(
                "A passed step cannot contain an error"
            )

        if (
            self.status != ExecutionStatus.PASSED
            and self.error is None
        ):
            raise ValueError(
                "An unsuccessful step requires a reason"
            )

        return self


class FailureEvidence(ExecutionModel):
    test_id: str

    test_name: str

    failed_step_id: str | None = None

    failed_action: ActionType | None = None

    selector: BrowserSelector | None = None

    expected: EvidenceValue = None

    actual: EvidenceValue = None

    page_url: str | None = None

    screenshot_url: str | None = None

    javascript_errors: Annotated[
        list[EvidenceText],
        Field(max_length=30),
    ] = Field(default_factory=list)

    network_errors: Annotated[
        list[NetworkError],
        Field(max_length=30),
    ] = Field(default_factory=list)

    duration_ms: Duration = 0

    reason: ExecutionError


class TestExecutionResult(ExecutionModel):
    test_id: str

    name: str

    description: str

    expected_behavior: str

    status: ExecutionStatus

    steps: Annotated[
        list[StepExecutionResult],
        Field(max_length=MAX_TEST_STEPS),
    ] = Field(default_factory=list)

    duration_ms: Duration = 0

    final_url: str | None = None

    javascript_errors: Annotated[
        list[EvidenceText],
        Field(max_length=30),
    ] = Field(default_factory=list)

    network_errors: Annotated[
        list[NetworkError],
        Field(max_length=30),
    ] = Field(default_factory=list)

    failure: FailureEvidence | None = None

    @model_validator(mode="after")
    def validate_result(self):
        if self.status == ExecutionStatus.PASSED:
            if self.failure is not None:
                raise ValueError(
                    "A passed test cannot contain "
                    "failure evidence"
                )

            if not self.steps:
                raise ValueError(
                    "A passed test requires executed steps"
                )

            if any(
                step.status != ExecutionStatus.PASSED
                for step in self.steps
            ):
                raise ValueError(
                    "All steps must pass for a test to pass"
                )

            if not any(
                step.action.value.startswith("assert_")
                for step in self.steps
            ):
                raise ValueError(
                    "A passed test requires an assertion"
                )

        elif self.failure is None:
            raise ValueError(
                "An unsuccessful test requires "
                "failure evidence"
            )

        if self.failure is not None:
            if self.failure.test_id != self.test_id:
                raise ValueError(
                    "Failure evidence test ID mismatch"
                )

            if self.failure.test_name != self.name:
                raise ValueError(
                    "Failure evidence test name mismatch"
                )

        return self


class TestSuiteSummary(ExecutionModel):
    total: Count

    passed: Count = 0

    failed: Count = 0

    invalid: Count = 0

    errors: Count = 0

    inconclusive: Count = 0

    skipped: Count = 0

    @model_validator(mode="after")
    def validate_counts(self):
        classified = (
            self.passed
            + self.failed
            + self.invalid
            + self.errors
            + self.inconclusive
            + self.skipped
        )

        if classified != self.total:
            raise ValueError(
                "Execution counts must add up to total"
            )

        return self

    @classmethod
    def from_results(cls, results):
        return cls(
            total=len(results),

            passed=sum(
                result.status == ExecutionStatus.PASSED
                for result in results
            ),

            failed=sum(
                result.status == ExecutionStatus.FAILED
                for result in results
            ),

            invalid=sum(
                result.status == ExecutionStatus.INVALID_TEST
                for result in results
            ),

            errors=sum(
                result.status == ExecutionStatus.ERROR
                for result in results
            ),

            inconclusive=sum(
                result.status == ExecutionStatus.INCONCLUSIVE
                for result in results
            ),

            skipped=sum(
                result.status == ExecutionStatus.SKIPPED
                for result in results
            ),
        )


class ExecuteTestsResponse(ExecutionModel):
    execution_id: str

    plan_id: str

    target_url: str

    summary: TestSuiteSummary

    results: Annotated[
        list[TestExecutionResult],
        Field(max_length=MAX_TEST_CASES),
    ]

    duration_ms: Duration

    error: ExecutionError | None = None

    @model_validator(mode="after")
    def validate_summary(self):
        expected = TestSuiteSummary.from_results(
            self.results
        )

        if self.summary != expected:
            raise ValueError(
                "Summary does not match individual results"
            )

        test_ids = [
            result.test_id
            for result in self.results
        ]

        if len(test_ids) != len(set(test_ids)):
            raise ValueError(
                "Execution results contain duplicate test IDs"
            )

        return self
