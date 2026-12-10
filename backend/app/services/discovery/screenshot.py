from datetime import datetime, timezone
from uuid import uuid4

from playwright.async_api import Page

from app.core.browser_config import SCREENSHOT_DIR


async def capture_discovery_screenshot(
    page: Page,
) -> str | None:
    from app.core.config import settings
    from app.services.targets.registry import JUDGEDESK_URL

    if (
        settings.environment == "production"
        and page.url == JUDGEDESK_URL
    ):
        return None

    SCREENSHOT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d-%H%M%S")

    filename = (
        f"discovery-{timestamp}-{uuid4().hex}.png"
    )

    screenshot_path = SCREENSHOT_DIR / filename

    try:
        await page.screenshot(
            path=str(screenshot_path),
            full_page=False,
            animations="disabled",
            timeout=10000,
            mask=[
                page.locator(
                    "input, textarea, [contenteditable]"
                )
            ],
        )

    except BaseException:
        screenshot_path.unlink(missing_ok=True)
        raise

    return (
        f"/artifacts/screenshots/{filename}"
    )
