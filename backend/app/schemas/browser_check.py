from typing import Literal

from pydantic import BaseModel, Field


class BrowserAssertion(BaseModel):
    name: str
    expected: str
    actual: str
    passed: bool


class BrowserCheckResponse(BaseModel):
    status: Literal["passed", "failed", "error"]

    browser_version: str | None = None

    page_title: str | None = None
    page_heading: str | None = None

    duration_ms: float = Field(ge=0)

    assertions: list[BrowserAssertion] = Field(
        default_factory=list
    )

    screenshot_url: str | None = None

    javascript_errors: list[str] = Field(
        default_factory=list
    )

    error: str | None = None
