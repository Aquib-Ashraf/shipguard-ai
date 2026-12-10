import re
from urllib.parse import urlsplit

from app.core.discovery_config import (
    discovery_settings,
)


class DiscoverySecurityError(ValueError):
    def __init__(
        self,
        code: str,
        message: str,
    ):
        self.code = code
        self.message = message

        super().__init__(message)


def invalid_url():
    return DiscoverySecurityError(
        code="invalid_url",
        message=(
            "Enter a valid HTTP or HTTPS website URL."
        ),
    )


def unauthorized_target():
    return DiscoverySecurityError(
        code="unauthorized_target",
        message=(
            "Discovery is restricted to configured "
            "DemoShop environments."
        ),
    )


def validate_target_url(url: str) -> str:
    if not isinstance(url, str):
        raise invalid_url()

    if (
        not url
        or len(url) > discovery_settings.max_url_length
        or re.search(r"[\x00-\x20\x7f]", url)
        or "\\" in url
    ):
        raise invalid_url()

    try:
        parsed = urlsplit(url)

        hostname = parsed.hostname
        port = parsed.port

    except ValueError:
        raise invalid_url() from None

    if parsed.scheme not in {"http", "https"}:
        raise invalid_url()

    if not hostname or not parsed.netloc:
        raise invalid_url()

    if (
        parsed.username is not None
        or parsed.password is not None
    ):
        raise invalid_url()

    if port == 0:
        raise invalid_url()

    if (
        parsed.query
        or parsed.fragment
        or "?" in url
        or "#" in url
        or "%" in url
    ):
        raise unauthorized_target()

    from app.services.targets.registry import get_target_profile

    profile = get_target_profile(url)

    if profile is not None and profile.external:
        return profile.url

    origin = f"{parsed.scheme}://{parsed.netloc}"

    if origin not in discovery_settings.allowed_origins:
        raise unauthorized_target()

    if parsed.path not in discovery_settings.allowed_paths:
        raise unauthorized_target()

    canonical_url = origin + parsed.path

    if canonical_url != url:
        raise unauthorized_target()

    return canonical_url
