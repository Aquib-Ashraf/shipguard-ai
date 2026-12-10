import asyncio
from app.services.targets.network_budget import (
    ExternalNetworkBudget,
    NetworkBudgetExceeded,
)
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from playwright.async_api import (
    BrowserContext,
    Page,
    Request,
    Response,
    Route,
    WebSocketRoute,
)

from app.core.discovery_config import discovery_settings
from app.schemas.discovery import FailedNetworkRequest
from app.services.discovery.network import is_allowed_request
from app.services.discovery.security import (
    validate_target_url,
)


@dataclass
class BrowserEvidence:
    javascript_errors: list[str] = field(
        default_factory=list
    )

    failed_requests: list[FailedNetworkRequest] = field(
        default_factory=list
    )

    navigation_blocked: bool = False
    truncated: bool = False


def safe_request_url(url: str) -> str:
    """Remove credentials, query strings and fragments."""

    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
        ):
            return "[unsupported URL]"

        host = parsed.hostname

        if ":" in host:
            host = f"[{host}]"

        if parsed.port is not None:
            host = f"{host}:{parsed.port}"

        origin = f"{parsed.scheme}://{host}"

        if origin not in discovery_settings.allowed_origins:
            return "[unauthorized destination]"

        # Report only paths that match the resource policy.
        path_url = origin + parsed.path

        for resource_type in (
            "script", "stylesheet", "image",
            "font", "fetch", "xhr", "document",
        ):
            if is_allowed_request(
                path_url,
                "GET",
                resource_type,
                origin + "/demo/fixed",
            ):
                return path_url[:300]

        if parsed.path in discovery_settings.allowed_paths:
            return path_url[:300]

        return origin + "/[restricted path]"

    except ValueError:
        return "[invalid URL]"


def record_failed_request(
    evidence: BrowserEvidence,
    request: Request,
    *,
    reason: str,
    status: int | None = None,
    blocked: bool = False,
):
    if (
        len(evidence.failed_requests)
        >= discovery_settings.max_failed_requests
    ):
        evidence.truncated = True
        return

    item = FailedNetworkRequest(
        url=safe_request_url(request.url),
        method=request.method[:12],
        resource_type=request.resource_type[:30],
        status=status,
        reason=reason,
        blocked_by_policy=blocked,
    )

    evidence.failed_requests.append(item)


async def install_network_guard(
    context: BrowserContext,
    page: Page,
    target_url: str,
    *,
    allow_test_navigation: bool = False,
) -> BrowserEvidence:
    target_url = validate_target_url(target_url)

    evidence = BrowserEvidence()
    external_budget = ExternalNetworkBudget()

    handled_failures = set()

    def mark_navigation_blocked(request: Request):
        if request.is_navigation_request():
            evidence.navigation_blocked = True

    async def handle_route(route: Route):
        request = route.request

        allowed = is_allowed_request(
            request.url,
            request.method,
            request.resource_type,
            target_url,
            allow_test_navigation=allow_test_navigation,
        )

        if not allowed:
            mark_navigation_blocked(request)

            handled_failures.add(request)

            record_failed_request(
                evidence,
                request,
                reason="Blocked by discovery policy",
                blocked=True,
            )

            await route.abort("blockedbyclient")
            return

        upstream = None

        try:
            from app.services.targets.registry import (
                get_target_profile,
            )
            from app.services.targets.secure_fetch import (
                fetch_external,
            )

            profile = get_target_profile(target_url)

            if profile is not None and profile.external:
                external = await fetch_external(
                    request.url,
                    request.method.upper(),
                    budget=external_budget,
                )

                await route.fulfill(
                    status=external.status,
                    headers=external.headers,
                    body=external.body,
                )

                return

            # Fetch without following HTTP redirects.
            upstream = await route.fetch(
                max_redirects=0,
                timeout=10000,
            )

            if 300 <= upstream.status < 400:
                mark_navigation_blocked(request)

                handled_failures.add(request)

                record_failed_request(
                    evidence,
                    request,
                    status=upstream.status,
                    reason="Redirect response blocked",
                    blocked=True,
                )

                await route.abort("blockedbyclient")
                return

            await route.fulfill(response=upstream)

        except NetworkBudgetExceeded:
            mark_navigation_blocked(request)
            evidence.truncated = True
            handled_failures.add(request)

            record_failed_request(
                evidence,
                request,
                reason="External network budget exceeded",
                blocked=True,
            )

            await route.abort("blockedbyclient")

        except asyncio.CancelledError:
            raise

        except Exception:
            handled_failures.add(request)

            record_failed_request(
                evidence,
                request,
                reason="Resource request failed",
            )

            try:
                await route.abort("failed")
            except Exception:
                pass

        finally:
            if upstream is not None:
                await upstream.dispose()

    def handle_request_failed(request: Request):
        if request in handled_failures:
            handled_failures.discard(request)
            return

        record_failed_request(
            evidence,
            request,
            reason="Browser network request failed",
        )

    def handle_response(response: Response):
        if response.status >= 400:
            record_failed_request(
                evidence,
                response.request,
                status=response.status,
                reason="HTTP error response",
            )

    def handle_page_error(_error):
        if (
            len(evidence.javascript_errors)
            >= discovery_settings.max_javascript_errors
        ):
            evidence.truncated = True
            return

        # Avoid exposing arbitrary website error messages,
        # stack traces, URLs or possible credentials.
        evidence.javascript_errors.append(
            "Uncaught JavaScript runtime error"
        )

    async def block_websocket(
        websocket: WebSocketRoute,
    ):
        # Do not connect to the upstream WebSocket server.
        await websocket.close(
            code=1008,
            reason="Blocked by discovery policy",
        )

    async def close_extra_page(extra_page: Page):
        if extra_page != page:
            await extra_page.close()

    page.on("pageerror", handle_page_error)

    context.on(
        "requestfailed",
        handle_request_failed,
    )

    context.on("response", handle_response)
    context.on("page", close_extra_page)

    await context.route_web_socket(
        "**/*",
        block_websocket,
    )

    await context.route(
        "**/*",
        handle_route,
    )

    return evidence
