from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DiscoveryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str = Field(
        min_length=1,
        max_length=2048,
        description="Authorized DemoShop website URL",
    )


class ElementSelector(BaseModel):
    strategy: Literal[
        "testid",
        "role",
        "label",
        "id",
        "css",
    ]

    value: str

    role: str | None = None
    name: str | None = None

    exact: bool = True

    scope: str | None = None
    index: int | None = Field(
        default=None,
        ge=0,
    )

    match_count: int = Field(
        default=0,
        ge=0,
    )

    verified: bool = False


class DiscoveredElement(BaseModel):
    element_id: str

    element_type: Literal[
        "button",
        "input",
        "textarea",
        "select",
        "link",
        "other",
    ]

    tag: str

    text: str | None = None
    accessible_label: str | None = None

    id: str | None = None
    name: str | None = None
    placeholder: str | None = None
    input_type: str | None = None
    test_id: str | None = None

    role: str | None = None
    aria_label: str | None = None
    aria_labelledby: str | None = None
    aria_describedby: str | None = None
    aria_expanded: str | None = None
    aria_checked: str | None = None

    required: bool = False
    disabled: bool = False
    visible: bool = True

    form_id: str | None = None
    parent_test_id: str | None = None
    parent_text: str | None = None

    selector: ElementSelector | None = None


class DiscoveredHeading(BaseModel):
    level: int = Field(ge=1, le=6)
    text: str


class DiscoveredLink(BaseModel):
    text: str | None = None
    href: str | None = None

    accessible_label: str | None = None
    test_id: str | None = None

    visible: bool = True

    selector: ElementSelector | None = None


class DiscoveredImage(BaseModel):
    src: str | None = None
    alt: str | None = None

    visible: bool = True

    loading_status: Literal[
        "loaded",
        "failed",
        "pending",
    ]

    natural_width: int = Field(
        default=0,
        ge=0,
    )

    natural_height: int = Field(
        default=0,
        ge=0,
    )


class DiscoveredForm(BaseModel):
    form_id: str

    id: str | None = None
    name: str | None = None
    test_id: str | None = None

    accessible_label: str | None = None
    method: str | None = None
    action: str | None = None

    field_element_ids: list[str] = Field(
        default_factory=list,
    )


class SelectOption(BaseModel):
    label: str
    disabled: bool = False


class DiscoveredSelect(BaseModel):
    element_id: str

    multiple: bool = False

    options: list[SelectOption] = Field(
        default_factory=list,
    )


class FailedNetworkRequest(BaseModel):
    url: str
    method: str
    resource_type: str

    status: int | None = None

    reason: str | None = None

    blocked_by_policy: bool = False


class DiscoveryError(BaseModel):
    code: Literal[
        "invalid_url",
        "unauthorized_target",
        "unauthorized_navigation",
        "navigation_failed",
        "browser_timeout",
        "browser_error",
        "extraction_failed",
        "discovery_busy",
        "internal_error",
    ]

    message: str


class DiscoveryCounts(BaseModel):
    buttons: int = Field(default=0, ge=0)
    inputs: int = Field(default=0, ge=0)
    links: int = Field(default=0, ge=0)
    images: int = Field(default=0, ge=0)
    forms: int = Field(default=0, ge=0)
    selects: int = Field(default=0, ge=0)


class DiscoveryResponse(BaseModel):
    status: Literal[
        "success",
        "error",
    ]

    target_url: str

    final_url: str | None = None
    page_title: str | None = None

    http_status: int | None = Field(
        default=None,
        ge=100,
        le=599,
    )

    counts: DiscoveryCounts = Field(
        default_factory=DiscoveryCounts,
    )

    headings: list[DiscoveredHeading] = Field(
        default_factory=list,
    )

    elements: list[DiscoveredElement] = Field(
        default_factory=list,
    )

    visible_text: str = ""

    links: list[DiscoveredLink] = Field(
        default_factory=list,
    )

    images: list[DiscoveredImage] = Field(
        default_factory=list,
    )

    forms: list[DiscoveredForm] = Field(
        default_factory=list,
    )

    selects: list[DiscoveredSelect] = Field(
        default_factory=list,
    )

    javascript_errors: list[str] = Field(
        default_factory=list,
    )

    failed_network_requests: list[
        FailedNetworkRequest
    ] = Field(
        default_factory=list,
    )

    screenshot_url: str | None = None

    duration_ms: int = Field(
        default=0,
        ge=0,
    )

    truncated: bool = False

    error: DiscoveryError | None = None
