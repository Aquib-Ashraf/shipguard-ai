from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

from playwright.async_api import (
    Page,
    Response,
    Error as PlaywrightError,
    TimeoutError as PlaywrightTimeoutError,
)

from app.core.testing_config import testing_config

from app.services.discovery.browser_session import (
    BrowserEvidence,
)

from app.services.discovery.network import (
    is_allowed_request,
)

from app.services.discovery.security import (
    DiscoverySecurityError,
    validate_target_url,
)

from app.services.testing.errors import (
    InvalidTestError,
    ExecutionInfrastructureError,
    InconclusiveError,
)


@dataclass
class NavigationState:
    url: str | None = None
    http_status: int | None = None

    def clear(self):
        self.url = None
        self.http_status = None


def validate_test_target(target_url: str) -> str:

    try:
        return validate_target_url(target_url)

    except DiscoverySecurityError as exc:

        raise InvalidTestError(
            exc.code,
            exc.message,
        ) from None


def validate_destination(
    url: str,
    target_url: str,
) -> str:

    if not is_allowed_request(
        url,
        "GET",
        "document",
        target_url,
        allow_test_navigation=True,
    ):
        raise InvalidTestError(
            "unauthorized_navigation",
            "The navigation destination is not authorized.",
        )

    return url


def resolve_navigation_url(
    target_url: str,
    destination: str,
) -> str:

    target_url = validate_test_target(target_url)

    if (
        not isinstance(destination, str)
        or not destination
        or len(destination) > 2048
        or any(
            ord(char) <= 32 or ord(char) == 127
            for char in destination
        )
        or "\\" in destination
        or "%" in destination
        or "?" in destination
        or "#" in destination
        or destination.startswith("//")
    ):
        raise InvalidTestError(
            "invalid_navigation_path",
            "The navigation path is invalid.",
        )

    if destination == "@about":
        version = urlsplit(target_url).path.rstrip("/").split("/")[-1]

        if version not in {"buggy", "fixed"}:
            raise InvalidTestError(
                "invalid_navigation_path",
                "Unsupported demo environment.",
            )

        resolved = urljoin(
            target_url,
            f"/api/demo/{version}/about",
        )

        return validate_destination(
            resolved,
            target_url,
        )

    if destination in {".", "./"}:
        return target_url

    if ".." in destination.split("/"):
        raise InvalidTestError(
            "invalid_navigation_path",
            "Parent directory navigation is not supported.",
        )

    try:
        parsed = urlsplit(destination)

        if parsed.scheme:
            resolved = destination

        else:
            resolved = urljoin(
                target_url + "/",
                destination,
            )

    except ValueError:

        raise InvalidTestError(
            "invalid_navigation_path",
            "The navigation path is invalid.",
        ) from None

    return validate_destination(
        resolved,
        target_url,
    )


def install_navigation_tracking(
    page: Page,
    target_url: str,
) -> NavigationState:

    state = NavigationState()

    def handle_response(response: Response):

        request = response.request

        if not request.is_navigation_request():
            return

        try:
            if request.frame != page.main_frame:
                return

        except PlaywrightError:
            return

        if not is_allowed_request(
            response.url,
            request.method,
            "document",
            target_url,
            allow_test_navigation=True,
        ):
            return

        state.url = response.url
        state.http_status = response.status

    page.on("response", handle_response)

    return state


def ensure_authorized_page(
    page: Page,
    target_url: str,
    evidence: BrowserEvidence,
):

    if evidence.navigation_blocked:
        raise InvalidTestError(
            "unauthorized_navigation",
            "An unauthorized navigation was blocked.",
        )

    validate_destination(
        page.url,
        target_url,
    )


async def navigate(
    page: Page,
    target_url: str,
    destination: str,
    evidence: BrowserEvidence,
    state: NavigationState,
) -> int:

    url = resolve_navigation_url(
        target_url,
        destination,
    )

    state.clear()

    try:
        response = await page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=(
                testing_config.navigation_timeout_ms
            ),
        )

        ensure_authorized_page(
            page,
            target_url,
            evidence,
        )

        if response is None:
            raise InconclusiveError(
                "missing_navigation_response",
                "No document response was available.",
            )

        if url == target_url and response.status == 200:

            from app.services.targets.registry import get_target_profile

            profile = get_target_profile(target_url)

            if profile is None:
                raise InvalidTestError(
                    "unauthorized_target",
                    "Target profile unavailable.",
                )

            await page.locator(
                profile.readiness_selector
            ).wait_for(
                state="visible",
                timeout=(
                    testing_config.action_timeout_ms
                ),
            )

        ensure_authorized_page(
            page,
            target_url,
            evidence,
        )

        if page.url != url:
            raise InvalidTestError(
                "unexpected_navigation",
                "The page navigated to an unexpected destination.",
            )

        state.url = response.url
        state.http_status = response.status

        return response.status

    except PlaywrightTimeoutError:

        if evidence.navigation_blocked:
            raise InvalidTestError(
                "unauthorized_navigation",
                "An unauthorized navigation was blocked.",
            ) from None

        raise ExecutionInfrastructureError(
            "navigation_timeout",
            "Navigation did not complete within the timeout.",
        ) from None

    except PlaywrightError:

        if evidence.navigation_blocked:
            raise InvalidTestError(
                "unauthorized_navigation",
                "An unauthorized navigation was blocked.",
            ) from None

        raise ExecutionInfrastructureError(
            "navigation_failed",
            "The browser could not complete navigation.",
        ) from None
