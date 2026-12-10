import asyncio
import logging

from datetime import datetime, timezone
from uuid import uuid4

from app.core.browser_config import SCREENSHOT_DIR
from app.core.testing_config import testing_config

from app.services.discovery.sanitizer import (
    sanitize_text,
)

from app.services.testing.browser_session import (
    TestBrowserSession,
)

from app.services.testing.navigation import (
    ensure_authorized_page,
)


logger = logging.getLogger(__name__)


async def capture_failure_screenshot(
    session: TestBrowserSession,
) -> str | None:

    from app.core.config import settings
    from app.services.targets.registry import JUDGEDESK_URL

    if (
        settings.environment == "production"
        and session.target_url == JUDGEDESK_URL
    ):
        return None

    page = session.page
    screenshot_path = None

    try:

        if page.is_closed():
            return None

        ensure_authorized_page(
            page,
            session.target_url,
            session.evidence,
        )

        SCREENSHOT_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%dT%H%M%S%fZ")

        filename = (
            f"test-failure-{timestamp}-"
            f"{uuid4().hex}.png"
        )

        screenshot_path = SCREENSHOT_DIR / filename

        async with asyncio.timeout(
            testing_config.screenshot_timeout_ms / 1000
        ):

            await page.screenshot(
                path=str(screenshot_path),
                type="png",
                full_page=False,
                animations="disabled",
                timeout=(
                    testing_config.screenshot_timeout_ms
                ),
                mask=[
                    page.locator(
                        "input, textarea, select, "
                        "[contenteditable]"
                    )
                ],
            )

        return f"/artifacts/screenshots/{filename}"

    except asyncio.CancelledError:

        if screenshot_path is not None:
            screenshot_path.unlink(missing_ok=True)

        raise

    except Exception as exc:

        if screenshot_path is not None:
            screenshot_path.unlink(missing_ok=True)

        logger.warning(
            "Failure screenshot unavailable: %s",
            type(exc).__name__,
        )

        return None


def collect_browser_evidence(
    session: TestBrowserSession,
) -> dict:

    evidence = session.evidence

    page_url = None

    try:

        if not session.page.is_closed():

            ensure_authorized_page(
                session.page,
                session.target_url,
                evidence,
            )

            page_url = session.page.url

    except Exception:
        pass

    return {
        "page_url": page_url,

        "javascript_errors": [
            sanitize_text(message, maximum=500)
            for message in evidence.javascript_errors
        ],

        "failed_network_requests": [
            request.model_dump(mode="json")
            for request in evidence.failed_requests
        ],
    }
