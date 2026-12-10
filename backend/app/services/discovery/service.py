import asyncio
import logging
from time import perf_counter

from app.schemas.discovery import (
    DiscoveryError,
    DiscoveryResponse,
)

from app.services.browser import (
    BrowserServiceError,
    browser_service,
)

from app.services.discovery.browser_session import (
    BrowserEvidence,
    install_network_guard,
)

from app.services.discovery.extractor import (
    ExtractionResult,
    extract_page,
)

from app.services.discovery.navigation import (
    DiscoveryNavigationError,
    navigate_to_target,
)

from app.services.discovery.sanitizer import (
    sanitize_text,
)

from app.services.discovery.screenshot import (
    capture_discovery_screenshot,
)

from app.services.discovery.security import (
    DiscoverySecurityError,
    validate_target_url,
)


logger = logging.getLogger(__name__)

DISCOVERY_TIMEOUT_SECONDS = 90


ERROR_MESSAGES = {
    "invalid_url":
        "Enter a valid website URL.",

    "unauthorized_target":
        "The target is not an authorized DemoShop URL.",

    "unauthorized_navigation":
        "An unauthorized navigation was blocked.",

    "navigation_failed":
        "The browser could not load the website.",

    "browser_timeout":
        "Website discovery exceeded the allowed time.",

    "browser_error":
        "The browser could not complete discovery.",

    "extraction_failed":
        "The rendered website could not be inspected.",

    "discovery_busy":
        "Another discovery operation is running.",

    "internal_error":
        "An unexpected discovery error occurred.",
}


def elapsed_ms(started: float) -> int:
    return max(
        0,
        round((perf_counter() - started) * 1000),
    )


def error_response(
    code: str,
    *,
    target_url: str = "",
    duration_ms: int = 0,
    evidence: BrowserEvidence | None = None,
    final_url: str | None = None,
    page_title: str | None = None,
    http_status: int | None = None,
) -> DiscoveryResponse:
    evidence = evidence or BrowserEvidence()

    if code not in ERROR_MESSAGES:
        code = "internal_error"

    return DiscoveryResponse(
        status="error",
        target_url=target_url,
        final_url=final_url,
        page_title=page_title,
        http_status=http_status,
        javascript_errors=evidence.javascript_errors,
        failed_network_requests=evidence.failed_requests,
        duration_ms=duration_ms,
        truncated=evidence.truncated,
        error=DiscoveryError(
            code=code,
            message=ERROR_MESSAGES[code],
        ),
    )


async def discover_website(
    url: str,
) -> DiscoveryResponse:
    started = perf_counter()

    target_url = ""
    final_url = None
    page_title = None
    http_status = None

    evidence = BrowserEvidence()

    stage = "validation"

    def failure(code: str) -> DiscoveryResponse:
        return error_response(
            code,
            target_url=target_url,
            final_url=final_url,
            page_title=page_title,
            http_status=http_status,
            duration_ms=elapsed_ms(started),
            evidence=evidence,
        )

    try:
        target_url = validate_target_url(url)

        async with asyncio.timeout(
            DISCOVERY_TIMEOUT_SECONDS
        ):
            stage = "browser"

            async with browser_service.session(
                restricted=True
            ) as session:
                page = session.page

                stage = "network_guard"

                evidence = await install_network_guard(
                    page.context,
                    page,
                    target_url,
                )

                stage = "navigation"

                navigation = await navigate_to_target(
                    page,
                    target_url,
                    evidence,
                )

                final_url = navigation.final_url

                page_title = sanitize_text(
                    navigation.page_title,
                    maximum=300,
                )

                http_status = navigation.http_status

                stage = "extraction"

                extraction: ExtractionResult = (
                    await extract_page(page)
                )

                stage = "screenshot"

                screenshot_url = (
                    await capture_discovery_screenshot(
                        page
                    )
                )

                stage = "final_validation"

                if (
                    evidence.navigation_blocked
                    or page.url != target_url
                ):
                    raise DiscoveryNavigationError(
                        "unauthorized_navigation",
                        ERROR_MESSAGES[
                            "unauthorized_navigation"
                        ],
                    )

                stage = "cleanup"

        return DiscoveryResponse(
            status="success",
            target_url=target_url,
            final_url=final_url,
            page_title=page_title,
            http_status=http_status,
            counts=extraction.counts,
            headings=extraction.headings,
            elements=extraction.elements,
            visible_text=extraction.visible_text,
            links=extraction.links,
            images=extraction.images,
            forms=extraction.forms,
            selects=extraction.selects,
            javascript_errors=(
                evidence.javascript_errors
            ),
            failed_network_requests=(
                evidence.failed_requests
            ),
            screenshot_url=screenshot_url,
            duration_ms=elapsed_ms(started),
            truncated=(
                extraction.truncated
                or evidence.truncated
            ),
            error=None,
        )

    except DiscoverySecurityError as error:
        return failure(error.code)

    except DiscoveryNavigationError as error:
        return failure(error.code)

    except TimeoutError:
        logger.warning(
            "Discovery deadline exceeded at stage=%s",
            stage,
        )

        return failure("browser_timeout")

    except BrowserServiceError as error:
        cause = error.__cause__

        if isinstance(
            cause,
            DiscoveryNavigationError,
        ):
            return failure(cause.code)

        if isinstance(
            cause,
            DiscoverySecurityError,
        ):
            return failure(cause.code)

        logger.warning(
            "Browser discovery failed at stage=%s",
            stage,
        )

        return failure("browser_error")

    except asyncio.CancelledError:
        raise

    except Exception as error:
        logger.error(
            "Discovery failed at stage=%s type=%s",
            stage,
            type(error).__name__,
        )

        if stage == "extraction":
            return failure("extraction_failed")

        if stage in {
            "browser",
            "network_guard",
            "screenshot",
            "cleanup",
        }:
            return failure("browser_error")

        return failure("internal_error")
