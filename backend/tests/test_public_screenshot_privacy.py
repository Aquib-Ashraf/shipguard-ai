from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.core.config import settings

from app.services.targets.registry import JUDGEDESK_URL

from app.services.discovery.screenshot import (
    capture_discovery_screenshot,
)

from app.services.testing.evidence import (
    capture_failure_screenshot,
)


@pytest.mark.asyncio
async def test_public_external_discovery_screenshot_blocked(
    monkeypatch,
):
    monkeypatch.setattr(
        settings, "environment", "production"
    )

    page = SimpleNamespace(
        url=JUDGEDESK_URL,
        screenshot=AsyncMock(),
    )

    result = await capture_discovery_screenshot(page)

    assert result is None
    page.screenshot.assert_not_awaited()


@pytest.mark.asyncio
async def test_public_external_failure_screenshot_blocked(
    monkeypatch,
):
    monkeypatch.setattr(
        settings, "environment", "production"
    )

    page = SimpleNamespace(
        url=JUDGEDESK_URL,
        screenshot=AsyncMock(),
    )

    session = SimpleNamespace(
        target_url=JUDGEDESK_URL,
        page=page,
    )

    result = await capture_failure_screenshot(session)

    assert result is None
    page.screenshot.assert_not_awaited()
