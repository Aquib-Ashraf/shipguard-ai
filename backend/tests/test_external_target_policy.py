import pytest

from app.services.discovery.security import (
    validate_target_url,
    DiscoverySecurityError,
)

from app.services.discovery.network import (
    is_allowed_request,
)

from app.services.targets.registry import (
    JUDGEDESK_URL,
)

from app.services.targets.secure_fetch import (
    resolve_public_addresses,
)


@pytest.fixture(autouse=True)
def enable_external(monkeypatch):
    monkeypatch.setenv(
        "ENABLE_EXTERNAL_TARGETS",
        "true",
    )


def test_authorized_external_target():
    assert (
        validate_target_url(JUDGEDESK_URL)
        == JUDGEDESK_URL
    )


def test_disabled_external_target(monkeypatch):
    monkeypatch.setenv(
        "ENABLE_EXTERNAL_TARGETS",
        "false",
    )

    with pytest.raises(DiscoverySecurityError):
        validate_target_url(JUDGEDESK_URL)


@pytest.mark.parametrize("url", [
    "https://google.com/",
    "https://judgedesk.onrender.com/admin",
    "https://judgedesk.onrender.com/?x=1",
    "https://judgedesk.onrender.com/#test",
    "http://judgedesk.onrender.com/",
    "https://judgedesk.onrender.com.evil.com/",
    "http://127.0.0.1:22/",
    "http://169.254.169.254/",
    "https://user@judgedesk.onrender.com/",
    "file:///etc/passwd",
])
def test_reject_unauthorized_target(url):
    with pytest.raises(DiscoverySecurityError):
        validate_target_url(url)


@pytest.mark.parametrize(
    "path,method,resource_type,expected",
    [
        ("/", "GET", "document", True),
        ("/assets/index.js", "GET", "script", True),
        ("/assets/index.css", "GET", "stylesheet", True),
        ("/admin", "GET", "document", False),
        ("/", "POST", "document", False),
        ("/socket.io/", "POST", "xhr", False),
        ("/socket.io/", "GET", "xhr", False),
        ("/api/users", "GET", "fetch", False),
        ("/assets/../admin.js", "GET", "script", False),
        ("/assets/test.js?x=1", "GET", "script", False),
    ],
)
def test_external_request_policy(
    path,
    method,
    resource_type,
    expected,
):
    url = JUDGEDESK_URL.rstrip("/") + path

    assert is_allowed_request(
        url,
        method,
        resource_type,
        JUDGEDESK_URL,
    ) is expected


@pytest.mark.parametrize("address", [
    "127.0.0.1",
    "10.0.0.1",
    "192.168.1.1",
    "169.254.169.254",
    "172.16.0.1",
    "::1",
    "fc00::1",
    "fe80::1",
])
def test_private_dns_destination(
    monkeypatch,
    address,
):
    monkeypatch.setattr(
        "socket.getaddrinfo",
        lambda *args, **kwargs: [
            (0, 0, 0, "", (address, 443))
        ],
    )

    with pytest.raises(ValueError):
        resolve_public_addresses("example.com")


def test_cross_origin_resource_blocked():
    assert not is_allowed_request(
        "https://example.com/assets/index.js",
        "GET",
        "script",
        JUDGEDESK_URL,
    )
