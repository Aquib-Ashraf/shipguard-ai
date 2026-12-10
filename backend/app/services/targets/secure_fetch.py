import asyncio
import http.client
import ipaddress
import socket
import ssl
import certifi

from app.services.targets.network_budget import ExternalNetworkBudget

from dataclasses import dataclass
from urllib.parse import urlsplit


MAX_RESPONSE_BYTES = 10 * 1024 * 1024
REQUEST_TIMEOUT = 20


@dataclass(frozen=True)
class ExternalResponse:
    status: int
    headers: dict[str, str]
    body: bytes


def resolve_public_addresses(hostname: str) -> list[str]:
    records = socket.getaddrinfo(
        hostname,
        443,
        type=socket.SOCK_STREAM,
    )

    addresses = sorted({
        record[4][0]
        for record in records
    })

    if not addresses:
        raise ValueError("No destination addresses")

    for address in addresses:
        ip = ipaddress.ip_address(address)

        if (
            not ip.is_global
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_private
        ):
            raise ValueError("Unsafe destination")

    return addresses


class PinnedHTTPSConnection(http.client.HTTPSConnection):

    def __init__(self, hostname: str, address: str):
        super().__init__(
            hostname,
            port=443,
            timeout=REQUEST_TIMEOUT,
            context=ssl.create_default_context(
                cafile=certifi.where(),
            ),
        )

        self.address = address

    def connect(self):
        raw_socket = socket.create_connection(
            (self.address, 443),
            timeout=REQUEST_TIMEOUT,
        )

        try:
            self.sock = self._context.wrap_socket(
                raw_socket,
                server_hostname=self.host,
            )
        except Exception:
            raw_socket.close()
            raise


def fetch_external_sync(
    url: str,
    method: str,
    budget: ExternalNetworkBudget | None = None,
) -> ExternalResponse:

    from app.services.targets.registry import (
        get_authorized_targets,
    )

    parsed = urlsplit(url)

    allowed_origins = {
        target.origin
        for target in get_authorized_targets()
        if target.external
    }

    if (
        parsed.scheme != "https"
        or f"{parsed.scheme}://{parsed.netloc}"
            not in allowed_origins
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or method not in {"GET", "HEAD"}
    ):
        raise ValueError("Unauthorized request")

    addresses = resolve_public_addresses(
        parsed.hostname
    )

    connection = PinnedHTTPSConnection(
        parsed.hostname,
        addresses[0],
    )

    try:
        connection.request(
            method,
            parsed.path or "/",
            headers={
                "Accept-Encoding": "identity",
                "User-Agent": "ShipGuard-AI/1.0",
                "Connection": "close",
            },
        )

        response = connection.getresponse()

        if 300 <= response.status < 400:
            raise ValueError("Redirect blocked")

        encoding = response.getheader(
            "Content-Encoding", "identity"
        ).strip().lower()

        if encoding != "identity":
            raise ValueError("Compressed response blocked")

        chunks = []
        size = 0

        while True:
            chunk = response.read(
                min(65536, MAX_RESPONSE_BYTES + 1 - size)
            )
            if not chunk:
                break

            size += len(chunk)
            if budget is not None:
                budget.consume(len(chunk))

            if size > MAX_RESPONSE_BYTES:
                raise ValueError("Response exceeds size limit")

            chunks.append(chunk)

        body = b"".join(chunks)

        if len(body) > MAX_RESPONSE_BYTES:
            raise ValueError("Response exceeds size limit")

        headers = {}

        allowed_headers = {
            "content-type",
            "content-encoding",
            "content-security-policy",
            "content-security-policy-report-only",
            "x-content-type-options",
            "cross-origin-resource-policy",
            "cross-origin-opener-policy",
            "cross-origin-embedder-policy",
            "referrer-policy",
        }

        for name, value in response.getheaders():
            name = name.lower()

            if name in allowed_headers:
                headers[name] = value

        return ExternalResponse(
            status=response.status,
            headers=headers,
            body=body,
        )

    finally:
        connection.close()



async def fetch_external(
    url: str,
    method: str,
    budget: ExternalNetworkBudget | None = None,
) -> ExternalResponse:

    budget = budget or ExternalNetworkBudget()
    budget.acquire()

    def worker():
        try:
            return fetch_external_sync(url, method, budget)
        finally:
            budget.release()

    try:
        future = asyncio.get_running_loop().run_in_executor(
            None, worker
        )
    except BaseException:
        budget.release()
        raise

    def observe_completion(completed):
        if not completed.cancelled():
            completed.exception()

    future.add_done_callback(observe_completion)

    return await asyncio.wait_for(
        asyncio.shield(future),
        timeout=30,
    )
