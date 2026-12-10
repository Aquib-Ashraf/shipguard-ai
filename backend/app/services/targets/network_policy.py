import re
from urllib.parse import urlsplit

from app.services.targets.registry import get_target_profile


STATIC_ASSET_PATTERN = re.compile(
    r"^/assets/[A-Za-z0-9_.-]+\."
    r"(?:js|css|svg|png|jpg|jpeg|webp|woff2?)$"
)


def is_allowed_external_request(
    url: str,
    method: str,
    resource_type: str,
    target_url: str,
) -> bool:

    profile = get_target_profile(target_url)

    if profile is None or not profile.external:
        return False

    if method.upper() not in {"GET", "HEAD"}:
        return False

    if (
        not url
        or len(url) > 2048
        or re.search(r"[\x00-\x20\x7f]", url)
        or "\\" in url
        or "%" in url
        or "?" in url
        or "#" in url
    ):
        return False

    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme != "https"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port not in (None, 443)
        ):
            return False

        origin = f"{parsed.scheme}://{parsed.netloc}"

    except ValueError:
        return False

    if origin != profile.origin:
        return False

    if resource_type == "document":
        return (
            method.upper() == "GET"
            and url == profile.url
        )

    if resource_type not in {
        "script",
        "stylesheet",
        "image",
        "font",
    }:
        return False

    return bool(
        STATIC_ASSET_PATTERN.fullmatch(parsed.path)
    )
