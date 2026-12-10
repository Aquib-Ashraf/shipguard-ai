import re
from urllib.parse import urlsplit

from app.core.discovery_config import discovery_settings


DEMO_API_PATHS = frozenset({
    "/api/demo/buggy/about",
    "/api/demo/fixed/about",
})

DEV_ASSET_PATTERNS = (
    re.compile(r"^/@vite/client$"),
    re.compile(r"^/@react-refresh$"),
    re.compile(
        r"^/src/(?:[A-Za-z0-9_.-]+/)*"
        r"[A-Za-z0-9_.-]+\."
        r"(?:js|jsx|ts|tsx|css|svg|png|jpg|webp)$"
    ),
    re.compile(
        r"^/node_modules/\.vite/deps/"
        r"[A-Za-z0-9_.-]+\.(?:js|css)$"
    ),
    re.compile(
        r"^/node_modules/vite/dist/client/"
        r"[A-Za-z0-9_.-]+\.m?js$"
    ),
)

PRODUCTION_ASSET_PATTERN = re.compile(
    r"^/assets/[A-Za-z0-9_.-]+\."
    r"(?:js|css|svg|png|jpg|webp|woff2?)$"
)

PUBLIC_ASSETS = frozenset({
    "/favicon.ico",
    "/vite.svg",
})

ASSET_RESOURCE_TYPES = frozenset({
    "script",
    "stylesheet",
    "image",
    "font",
    "other",
    "fetch",
})


def is_allowed_request(
    url: str,
    method: str,
    resource_type: str,
    target_url: str,
    *,
    allow_test_navigation: bool = False,
) -> bool:
    from app.services.targets.registry import get_target_profile
    from app.services.targets.network_policy import (
        is_allowed_external_request,
    )

    profile = get_target_profile(target_url)

    if profile is not None and profile.external:
        return is_allowed_external_request(
            url,
            method,
            resource_type,
            target_url,
        )

    if method.upper() not in {"GET", "HEAD"}:
        return False

    if (
        not url
        or len(url) > 2048
        or re.search(r"[\x00-\x20\x7f]", url)
        or "\\" in url
        or "%" in url
    ):
        return False

    try:
        parsed = urlsplit(url)
        target = urlsplit(target_url)

        if (
            parsed.scheme != "http"
            or parsed.hostname != "127.0.0.1"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port is None
            or parsed.fragment
        ):
            return False

        origin = f"{parsed.scheme}://{parsed.netloc}"

        target_origin = (
            f"{target.scheme}://{target.netloc}"
        )

    except ValueError:
        return False

    if origin not in discovery_settings.allowed_origins:
        return False

    if origin != target_origin:
        return False

    path = parsed.path

    if any(
        segment in {".", ".."}
        for segment in path.split("/")
    ):
        return False

    if resource_type == "document":
        if method.upper() != "GET":
            return False

        if url == target_url:
            return True

        if not allow_test_navigation:
            return False

        if target.path not in {
            "/demo/buggy",
            "/demo/fixed",
        }:
            return False

        about_path = f"/api{target.path}/about"

        return (
            path == about_path
            and path in DEMO_API_PATHS
            and not parsed.query
            and url == target_origin + about_path
        )

    if path in DEMO_API_PATHS:
        return (
            not parsed.query
            and resource_type in {"fetch", "xhr"}
        )

    if resource_type not in ASSET_RESOURCE_TYPES:
        return False

    if parsed.query:
        # Vite uses version and timestamp query parameters.
        if not re.fullmatch(
            r"(?:v|t)=[A-Za-z0-9_-]+",
            parsed.query,
        ):
            return False

    if path in PUBLIC_ASSETS:
        return True

    if PRODUCTION_ASSET_PATTERN.fullmatch(path):
        return True

    return any(
        pattern.fullmatch(path)
        for pattern in DEV_ASSET_PATTERNS
    )
