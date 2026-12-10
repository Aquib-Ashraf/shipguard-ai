from collections import deque
from time import monotonic
import base64
import os
import secrets

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


PUBLIC_PATHS = frozenset({
    "/api/health",
    "/demo/buggy",
    "/demo/fixed",
    "/api/demo/buggy/about",
    "/api/demo/fixed/about",
    "/favicon.ico",
    "/vite.svg",
})


def configure_deployment_security(app: FastAPI) -> None:
    username = os.environ.get(
        "DEPLOYMENT_USERNAME", "shipguard"
    )

    password = os.environ.get(
        "DEPLOYMENT_PASSWORD", ""
    )

    if len(password) < 16:
        raise RuntimeError(
            "Production requires a deployment password "
            "of at least 16 characters."
        )

    expected = base64.b64encode(
        f"{username}:{password}".encode("utf-8")
    ).decode("ascii")

    operation_requests = deque()

    @app.middleware("http")
    async def protect_deployment(request: Request, call_next):
        path = request.url.path

        if request.method in {"GET", "HEAD"}:
            if path in PUBLIC_PATHS or path.startswith("/assets/"):
                return await call_next(request)

        authorization = request.headers.get(
            "Authorization", ""
        )

        scheme, _, credentials = authorization.partition(" ")

        authorized = (
            scheme.lower() == "basic"
            and secrets.compare_digest(
                credentials.encode("utf-8"),
                expected.encode("ascii"),
            )
        )

        if not authorized:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Deployment access required."
                },
                headers={
                    "WWW-Authenticate": 'Basic realm="ShipGuard AI"',
                    "Cache-Control": "no-store",
                },
            )

        if path.startswith("/api/") and path not in {
            "/api/health",
            "/api/scan",
            "/api/scans",
            "/api/regression",
            "/api/demo/buggy/about",
            "/api/demo/fixed/about",
        } and not (
            request.method == "GET"
            and path.startswith("/api/scans/")
        ):
            return JSONResponse(
                status_code=404,
                content={"detail": "Endpoint unavailable."},
            )

        if request.method == "POST":
            origin = request.headers.get("origin")
            if (
                request.headers.get("sec-fetch-site")
                == "cross-site"
                or (
                    origin
                    and origin not in {
                        "http://" + request.headers.get("host", ""),
                        "https://" + request.headers.get("host", ""),
                    }
                )
            ):
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Cross-origin request blocked."},
                )

        if (
            request.method == "POST"
            and path in {"/api/scan", "/api/regression"}
        ):
            now = monotonic()

            while (
                operation_requests
                and now - operation_requests[0] >= 3600
            ):
                operation_requests.popleft()

            if len(operation_requests) >= 10:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Hourly operation limit reached."
                    },
                    headers={"Retry-After": "3600"},
                )

            operation_requests.append(now)

        response = await call_next(request)

        response.headers["Cache-Control"] = "no-store"

        return response
