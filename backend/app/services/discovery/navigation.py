from dataclasses import dataclass

from playwright.async_api import (
    Error as PlaywrightError,
    Page,
    TimeoutError as PlaywrightTimeoutError,
)

from app.core.discovery_config import discovery_settings
from app.services.discovery.browser_session import (
    BrowserEvidence,
)
from app.services.discovery.security import (
    DiscoverySecurityError,
    validate_target_url,
)


class DiscoveryNavigationError(RuntimeError):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


@dataclass(frozen=True)
class NavigationResult:
    final_url: str
    page_title: str
    http_status: int


async def navigate_to_target(
    page: Page,
    target_url: str,
    evidence: BrowserEvidence,
) -> NavigationResult:
    target_url = validate_target_url(target_url)

    page.set_default_timeout(
        discovery_settings.action_timeout_ms
    )

    page.set_default_navigation_timeout(
        discovery_settings.navigation_timeout_ms
    )

    try:
        response = await page.goto(
            target_url,
            wait_until="domcontentloaded",
            timeout=(
                discovery_settings.navigation_timeout_ms
            ),
        )

        if response is None:
            raise DiscoveryNavigationError(
                "navigation_failed",
                "The website returned no document response.",
            )

        # Wait for the rendered React storefront,
        # rather than only the initial HTML document.
        from app.services.targets.registry import get_target_profile

        profile = get_target_profile(target_url)

        if profile is None:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "Target profile unavailable.",
            )

        await page.locator(
            profile.readiness_selector
        ).wait_for(
            state="visible",
            timeout=(
                discovery_settings.action_timeout_ms
            ),
        )

        await page.locator(
            "body"
        ).wait_for(state="visible")

        if evidence.navigation_blocked:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "An unauthorized navigation was blocked.",
            )

        try:
            final_url = validate_target_url(page.url)

        except DiscoverySecurityError:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "The final website URL is not authorized.",
            ) from None

        if final_url != target_url:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "Unexpected website navigation was blocked.",
            )

        return NavigationResult(
            final_url=final_url,
            page_title=(
                await page.title()
            )[:300],
            http_status=response.status,
        )

    except PlaywrightTimeoutError:
        if evidence.navigation_blocked:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "An unauthorized navigation was blocked.",
            ) from None

        raise DiscoveryNavigationError(
            "browser_timeout",
            "The website did not render within the timeout.",
        ) from None

    except PlaywrightError:
        if evidence.navigation_blocked:
            raise DiscoveryNavigationError(
                "unauthorized_navigation",
                "An unauthorized navigation was blocked.",
            ) from None

        raise DiscoveryNavigationError(
            "navigation_failed",
            "The browser could not load the website.",
        ) from None
