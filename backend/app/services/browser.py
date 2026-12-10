import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator
from uuid import uuid4

from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    async_playwright,
)

from app.core.browser_config import (
    SCREENSHOT_DIR,
    browser_settings,
)


logger = logging.getLogger(__name__)


class BrowserServiceError(RuntimeError):
    """Raised when a browser session cannot complete."""


@dataclass
class BrowserSession:
    page: Page
    browser_version: str
    page_errors: list[str] = field(default_factory=list)


class BrowserService:
    """Reusable asynchronous Chromium automation service."""

    @asynccontextmanager
    async def session(self,*,restricted: bool = False,) -> AsyncIterator[BrowserSession]:
        browser: Browser | None = None
        context: BrowserContext | None = None

        try:
            async with async_playwright() as playwright:
                try:
                    browser = await playwright.chromium.launch(
                        headless=True,
                        timeout=(
                            browser_settings.browser_launch_timeout_ms
                        ),
                    )

                    context = await browser.new_context(
                        viewport={
                            "width": (
                                browser_settings.browser_viewport_width
                            ),
                            "height": (
                                browser_settings.browser_viewport_height
                            ),
                        },
                        service_workers="block" if restricted else "allow",
                    )

                    context.set_default_navigation_timeout(
                        browser_settings.browser_navigation_timeout_ms
                    )

                    context.set_default_timeout(
                        browser_settings.browser_action_timeout_ms
                    )

                    page = await context.new_page()

                    session = BrowserSession(
                        page=page,
                        browser_version=browser.version,
                    )

                    page.on(
                        "pageerror",
                        lambda error: session.page_errors.append(
                            str(error)
                        ),
                    )

                    yield session

                finally:
                    try:
                        if context is not None:
                            await context.close()
                    finally:
                        if browser is not None:
                            await browser.close()

        except Exception as exc:
            logger.exception("Browser session failed")

            raise BrowserServiceError(
                f"Browser session failed: {exc}"
            ) from exc

    async def capture_screenshot(self, page: Page) -> Path:
        """Capture a screenshot with a safe, unique filename."""

        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%dT%H%M%S%fZ"
        )

        filename = f"browser-{timestamp}-{uuid4().hex}.png"
        screenshot_path = SCREENSHOT_DIR / filename

        await page.screenshot(
            path=str(screenshot_path),
            full_page=True,
            type="png",
            timeout=browser_settings.browser_action_timeout_ms,
        )

        return screenshot_path


browser_service = BrowserService()
