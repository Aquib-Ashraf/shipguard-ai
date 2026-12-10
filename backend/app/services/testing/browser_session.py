from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator

from playwright.async_api import (
    Browser,
    Page,
)

from app.core.testing_config import testing_config

from app.services.browser import browser_service

from app.services.discovery.browser_session import (
    BrowserEvidence,
    install_network_guard,
)

from app.services.testing.navigation import (
    NavigationState,
    install_navigation_tracking,
    validate_test_target,
)


@dataclass
class TestBrowserSession:
    page: Page
    target_url: str
    evidence: BrowserEvidence
    navigation: NavigationState


@asynccontextmanager
async def suite_browser() -> AsyncIterator[Browser]:

    async with browser_service.launch_browser() as browser:
        yield browser


@asynccontextmanager
async def test_browser_session(
    browser: Browser,
    target_url: str,
) -> AsyncIterator[TestBrowserSession]:

    target_url = validate_test_target(target_url)

    async with browser_service.isolated_context(
        browser,
        restricted=True,
    ) as context:

        context.set_default_timeout(
            testing_config.action_timeout_ms
        )

        context.set_default_navigation_timeout(
            testing_config.navigation_timeout_ms
        )

        page = await context.new_page()

        evidence = await install_network_guard(
            context,
            page,
            target_url,
            allow_test_navigation=True,
        )

        navigation = install_navigation_tracking(
            page,
            target_url,
        )

        yield TestBrowserSession(
            page=page,
            target_url=target_url,
            evidence=evidence,
            navigation=navigation,
        )
