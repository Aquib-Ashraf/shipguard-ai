import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from dotenv import load_dotenv


load_dotenv()


def read_origins(
    variable: str,
    default: str,
) -> frozenset[str]:
    raw = os.getenv(variable, default)

    origins = set()

    for item in raw.split(","):
        origin = item.strip().rstrip("/")

        if not origin:
            continue

        try:
            parsed = urlsplit(origin)

            valid = (
                parsed.scheme == "http"
                and parsed.hostname == "127.0.0.1"
                and parsed.username is None
                and parsed.password is None
                and not parsed.path
                and not parsed.query
                and not parsed.fragment
                and parsed.port is not None
                and parsed.port != 0
                and origin == f"http://127.0.0.1:{parsed.port}"
            )

        except ValueError:
            valid = False

        if not valid:
            raise ValueError(
                f"Invalid origin configured in {variable}"
            )

        origins.add(origin)

    if not origins:
        raise ValueError(
            f"No origins configured in {variable}"
        )

    return frozenset(origins)


@dataclass(frozen=True)
class DiscoverySettings:
    allowed_origins: frozenset[str]

    allowed_paths: frozenset[str] = frozenset({
        "/demo/buggy",
        "/demo/fixed",
    })

    max_url_length: int = 2048
    max_elements: int = 100
    max_links: int = 50
    max_images: int = 30
    max_headings: int = 30
    max_forms: int = 20
    max_select_options: int = 30

    max_visible_text: int = 6000
    max_element_text: int = 300
    max_attribute_length: int = 300

    max_javascript_errors: int = 20
    max_failed_requests: int = 30

    navigation_timeout_ms: int = 20000
    action_timeout_ms: int = 10000
    total_timeout_seconds: int = 60


discovery_settings = DiscoverySettings(
    allowed_origins=read_origins(
        "DISCOVERY_ALLOWED_ORIGINS",
        (
            "http://127.0.0.1:5173,"
            "http://127.0.0.1:4173"
        ),
    ),
)
