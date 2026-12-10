import re

from enum import Enum
from typing import Annotated, Literal, Union
from urllib.parse import unquote, urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StringConstraints,
    field_validator,
    model_validator,
)


MAX_TEST_CASES = 10
MAX_TEST_STEPS = 15

MAX_SELECTOR_LENGTH = 300
MAX_INPUT_LENGTH = 2000
MAX_EXPECTED_LENGTH = 2000


Identifier = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$",
    ),
]

ShortText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=200,
    ),
]

DescriptionText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=1000,
    ),
]

SelectorText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=MAX_SELECTOR_LENGTH,
    ),
]

ExpectedText = Annotated[
    str,
    StringConstraints(
        max_length=MAX_EXPECTED_LENGTH,
    ),
]

InputText = Annotated[
    str,
    StringConstraints(
        max_length=MAX_INPUT_LENGTH,
    ),
]


class StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )


class ActionType(str, Enum):
    NAVIGATE = "navigate"
    CLICK = "click"
    FILL = "fill"

    ASSERT_VISIBLE = "assert_visible"
    ASSERT_ENABLED = "assert_enabled"
    ASSERT_DISABLED = "assert_disabled"
    ASSERT_EDITABLE = "assert_editable"
    ASSERT_NOT_EMPTY = "assert_not_empty"
    ASSERT_HIDDEN = "assert_hidden"
    ASSERT_TEXT = "assert_text"
    ASSERT_COUNT = "assert_count"
    ASSERT_VALUE = "assert_value"
    ASSERT_URL = "assert_url"
    ASSERT_HTTP_STATUS = "assert_http_status"


SelectorStrategy = Literal[
    "testid",
    "role",
    "label",
    "id",
    "css",
]


ALLOWED_ROLES = frozenset({
    "button",
    "link",
    "textbox",
    "searchbox",
    "checkbox",
    "radio",
    "combobox",
    "listbox",
    "option",
    "heading",
    "img",
    "form",
    "navigation",
    "main",
    "article",
    "list",
    "listitem",
    "status",
    "alert",
    "spinbutton",
    "tab",
    "tabpanel",
    "switch",
    "table",
    "row",
    "cell",
    "dialog",
})


class SelectorAtom(StrictModel):
    strategy: SelectorStrategy

    value: SelectorText

    name: SelectorText | None = None

    exact: Literal[True] = True

    @model_validator(mode="after")
    def validate_strategy(self):
        if self.strategy == "role":
            if self.value not in ALLOWED_ROLES:
                raise ValueError(
                    "Unsupported accessibility role"
                )

        elif self.name is not None:
            raise ValueError(
                "Selector name is supported only "
                "for role selectors"
            )

        if self.strategy == "css":
            if (
                ">>" in self.value
                or self.value.startswith("xpath=")
                or self.value.startswith("//")
                or self.value.startswith("..")
                or self.value.startswith("javascript:")
                or ":nth-match(" in self.value
                or re.search(
                    r"(^|[^\\]):nth-(child|of-type)\(",
                    self.value,
                )
            ):
                raise ValueError(
                    "Unsupported CSS selector syntax"
                )

        return self


class BrowserSelector(SelectorAtom):
    scope: SelectorAtom | None = None


def validate_relative_path(value: str) -> str:
    if not value:
        raise ValueError("Navigation path is required")

    if len(value) > 300:
        raise ValueError("Navigation path is too long")

    if value != value.strip():
        raise ValueError(
            "Navigation path contains surrounding whitespace"
        )

    if any(
        character.isspace()
        or ord(character) < 32
        or ord(character) == 127
        for character in value
    ):
        raise ValueError(
            "Navigation path contains invalid characters"
        )

    if (
        "\\" in value
        or "%" in value
        or value.startswith("//")
    ):
        raise ValueError(
            "Unsupported navigation path syntax"
        )

    try:
        parsed = urlsplit(value)

    except ValueError:
        raise ValueError(
            "Invalid navigation path"
        ) from None

    if (
        parsed.scheme
        or parsed.netloc
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "Only relative paths without query strings "
            "or fragments are supported"
        )

    decoded = unquote(parsed.path)

    if any(
        segment in {".", ".."}
        for segment in decoded.split("/")
    ):
        if decoded != ".":
            raise ValueError(
                "Path traversal is not permitted"
            )

    if "//" in decoded:
        raise ValueError(
            "Repeated path separators are not permitted"
        )

    return value


class StepBase(StrictModel):
    step_id: Identifier

    description: DescriptionText


class NavigateStep(StepBase):
    action: Literal["navigate"]

    path: Annotated[
        str,
        StringConstraints(
            min_length=1,
            max_length=300,
        ),
    ]

    @field_validator("path")
    @classmethod
    def validate_path(cls, value):
        return validate_relative_path(value)


class ClickStep(StepBase):
    action: Literal["click"]

    selector: BrowserSelector


class FillStep(StepBase):
    action: Literal["fill"]

    selector: BrowserSelector

    value: InputText = Field(repr=False)


class AssertEnabledStep(StepBase):
    action: Literal["assert_enabled"]

    selector: BrowserSelector


class AssertDisabledStep(StepBase):
    action: Literal["assert_disabled"]

    selector: BrowserSelector


class AssertEditableStep(StepBase):
    action: Literal["assert_editable"]

    selector: BrowserSelector


class AssertNotEmptyStep(StepBase):
    action: Literal["assert_not_empty"]

    selector: BrowserSelector


class AssertVisibleStep(StepBase):
    action: Literal["assert_visible"]

    selector: BrowserSelector


class AssertHiddenStep(StepBase):
    action: Literal["assert_hidden"]

    selector: BrowserSelector


class AssertTextStep(StepBase):
    action: Literal["assert_text"]

    selector: BrowserSelector

    expected: ExpectedText

    match: Literal[
        "exact",
        "contains",
    ] = "exact"


class AssertCountStep(StepBase):
    action: Literal["assert_count"]

    selector: BrowserSelector

    expected: Annotated[
        StrictInt,
        Field(ge=0, le=1000),
    ]


class AssertValueStep(StepBase):
    action: Literal["assert_value"]

    selector: BrowserSelector

    expected: ExpectedText = Field(repr=False)


class AssertUrlStep(StepBase):
    action: Literal["assert_url"]

    expected: Annotated[
        str,
        StringConstraints(
            min_length=1,
            max_length=300,
        ),
    ]

    @field_validator("expected")
    @classmethod
    def validate_expected(cls, value):
        return validate_relative_path(value)


class AssertHttpStatusStep(StepBase):
    action: Literal["assert_http_status"]

    expected: Annotated[
        StrictInt,
        Field(ge=100, le=599),
    ]


BrowserAction = Union[
    NavigateStep,
    ClickStep,
    FillStep,
]


Assertion = Union[
    AssertEnabledStep,
    AssertDisabledStep,
    AssertEditableStep,
    AssertNotEmptyStep,
    AssertVisibleStep,
    AssertHiddenStep,
    AssertTextStep,
    AssertCountStep,
    AssertValueStep,
    AssertUrlStep,
    AssertHttpStatusStep,
]


TestStep = Annotated[
    Union[
        NavigateStep,
        ClickStep,
        FillStep,
        AssertEnabledStep,
        AssertDisabledStep,
        AssertEditableStep,
        AssertNotEmptyStep,
        AssertVisibleStep,
        AssertHiddenStep,
        AssertTextStep,
        AssertCountStep,
        AssertValueStep,
        AssertUrlStep,
        AssertHttpStatusStep,
    ],
    Field(discriminator="action"),
]


ASSERTION_ACTIONS = frozenset({
    "assert_enabled",
    "assert_disabled",
    "assert_editable",
    "assert_not_empty",
    "assert_visible",
    "assert_hidden",
    "assert_text",
    "assert_count",
    "assert_value",
    "assert_url",
    "assert_http_status",
})


class TestCase(StrictModel):
    test_id: Identifier

    name: ShortText

    description: DescriptionText

    expected_behavior: DescriptionText

    steps: Annotated[
        list[TestStep],
        Field(
            min_length=1,
            max_length=MAX_TEST_STEPS,
        ),
    ]

    @model_validator(mode="after")
    def validate_steps(self):
        step_ids = [
            step.step_id
            for step in self.steps
        ]

        if len(step_ids) != len(set(step_ids)):
            raise ValueError(
                "Step IDs must be unique within a test"
            )

        if not any(
            step.action in ASSERTION_ACTIONS
            for step in self.steps
        ):
            raise ValueError(
                "Every test must contain at least "
                "one assertion"
            )

        return self


class TestPlan(StrictModel):
    plan_id: Identifier

    name: ShortText

    description: DescriptionText

    tests: Annotated[
        list[TestCase],
        Field(
            min_length=1,
            max_length=MAX_TEST_CASES,
        ),
    ]

    @model_validator(mode="after")
    def validate_test_ids(self):
        test_ids = [
            test.test_id
            for test in self.tests
        ]

        if len(test_ids) != len(set(test_ids)):
            raise ValueError(
                "Test IDs must be unique within a plan"
            )

        return self


class ExecuteTestsRequest(StrictModel):
    url: Annotated[
        str,
        StringConstraints(
            min_length=1,
            max_length=2048,
        ),
    ]

    plan: TestPlan
