import logging
import os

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
    async def launch_browser(
        self,
    ) -> AsyncIterator[Browser]:

        async with async_playwright() as playwright:

            from app.core.config import settings

            launch_options = {}

            if settings.environment == "production":
                launch_options = {
                    "chromium_sandbox": True,
                    "executable_path": (
                        "/usr/local/bin/shipguard-chromium"
                    ),
                    "env": {
                        **{
                            key: value
                            for key, value in os.environ.items()
                            if key in {
                                "PATH", "HOME", "LANG",
                                "LC_ALL", "TMPDIR",
                            }
                        },
                        "SHIPGUARD_CHROMIUM_EXECUTABLE": (
                            playwright.chromium.executable_path
                        ),
                    },
                    "args": [
                        "--proxy-server=http://127.0.0.1:1",
                        "--proxy-bypass-list=<-loopback>",
                        "--disable-quic",
                        "--disable-background-networking",
                        "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
                        "--host-resolver-rules=MAP * ~NOTFOUND",
                    ],
                }

            browser = await playwright.chromium.launch(
                **launch_options,
                headless=True,
                timeout=(
                    browser_settings.browser_launch_timeout_ms
                ),
            )

            try:
                yield browser

            finally:
                await browser.close()

    @asynccontextmanager
    async def isolated_context(
        self,
        browser: Browser,
        *,
        restricted: bool = False,
    ) -> AsyncIterator[BrowserContext]:

        context = await browser.new_context(
            viewport={
                "width": (
                    browser_settings.browser_viewport_width
                ),
                "height": (
                    browser_settings.browser_viewport_height
                ),
            },
            service_workers=(
                "block" if restricted else "allow"
            ),
        )

        try:
            context.set_default_navigation_timeout(
                browser_settings.browser_navigation_timeout_ms
            )

            context.set_default_timeout(
                browser_settings.browser_action_timeout_ms
            )

            yield context

        finally:
            await context.close()

    @asynccontextmanager
    async def session(
        self,
        *,
        restricted: bool = False,
    ) -> AsyncIterator[BrowserSession]:

        try:
            async with self.launch_browser() as browser:

                async with self.isolated_context(
                    browser,
                    restricted=restricted,
                ) as context:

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

        except Exception as exc:

            logger.error(
                "Browser session failed: %s",
                type(exc).__name__,
            )

            raise BrowserServiceError(
                "Browser session failed"
            ) from exc

    async def capture_screenshot(
        self,
        page: Page,
    ) -> Path:

        SCREENSHOT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%dT%H%M%S%fZ")

        filename = (
            f"browser-{timestamp}-{uuid4().hex}.png"
        )

        screenshot_path = SCREENSHOT_DIR / filename

        await page.screenshot(
            path=str(screenshot_path),
            full_page=True,
            type="png",
            timeout=(
                browser_settings.browser_action_timeout_ms
            ),
        )

        return screenshot_path


browser_service = BrowserService()
