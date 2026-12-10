import unittest

from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import (
    AsyncMock,
    patch,
)

from app.services.discovery.browser_session import (
    BrowserEvidence,
)

from app.services.discovery.extractor import (
    ExtractionResult,
)

from app.services.discovery.navigation import (
    DiscoveryNavigationError,
    NavigationResult,
)

from app.services.discovery.service import (
    discover_website,
    error_response,
)


MODULE = "app.services.discovery.service"

TARGET = "http://127.0.0.1:5173/demo/fixed"


class DiscoveryServiceTests(
    unittest.IsolatedAsyncioTestCase
):
    async def test_invalid_url(self):
        result = await discover_website(
            "not-a-url"
        )

        self.assertEqual(
            result.status,
            "error",
        )

        self.assertEqual(
            result.error.code,
            "invalid_url",
        )

    async def test_unauthorized_target(self):
        result = await discover_website(
            "https://example.com"
        )

        self.assertEqual(
            result.status,
            "error",
        )

        self.assertEqual(
            result.error.code,
            "unauthorized_target",
        )

    async def test_invalid_url_not_echoed(self):
        result = await discover_website(
            "http://user:PRIVATE_SECRET"
            "@127.0.0.1:5173/demo/fixed"
        )

        self.assertNotIn(
            "PRIVATE_SECRET",
            result.model_dump_json(),
        )

    async def run_mocked_discovery(
        self,
        *,
        navigation_error=None,
        extraction_error=None,
        screenshot_error=None,
        navigation_blocked=False,
    ):
        lifecycle = []

        page = SimpleNamespace(
            context=object(),
            url=TARGET,
        )

        @asynccontextmanager
        async def session(**kwargs):
            self.assertTrue(
                kwargs["restricted"]
            )

            lifecycle.append("opened")

            try:
                yield SimpleNamespace(
                    page=page
                )
            finally:
                lifecycle.append("closed")

        evidence = BrowserEvidence(
            navigation_blocked=(
                navigation_blocked
            )
        )

        with (
            patch(
                MODULE + ".browser_service.session",
                side_effect=session,
            ),
            patch(
                MODULE + ".install_network_guard",
                new=AsyncMock(
                    return_value=evidence
                ),
            ),
            patch(
                MODULE + ".navigate_to_target",
                new=AsyncMock(
                    return_value=NavigationResult(
                        final_url=TARGET,
                        page_title="DemoShop",
                        http_status=200,
                    ),
                    side_effect=navigation_error,
                ),
            ),
            patch(
                MODULE + ".extract_page",
                new=AsyncMock(
                    return_value=ExtractionResult(),
                    side_effect=extraction_error,
                ),
            ),
            patch(
                MODULE
                + ".capture_discovery_screenshot",
                new=AsyncMock(
                    return_value=(
                        "/artifacts/screenshots/"
                        "discovery-test.png"
                    ),
                    side_effect=screenshot_error,
                ),
            ),
        ):
            result = await discover_website(
                TARGET
            )

        self.assertEqual(
            lifecycle,
            ["opened", "closed"],
        )

        return result

    async def test_success_and_cleanup(self):
        result = await self.run_mocked_discovery()

        self.assertEqual(
            result.status,
            "success",
        )

        self.assertEqual(
            result.final_url,
            TARGET,
        )

        self.assertEqual(
            result.http_status,
            200,
        )

        self.assertIsNone(result.error)

        self.assertTrue(
            result.screenshot_url.endswith(".png")
        )

    async def test_navigation_failure_cleanup(self):
        result = await self.run_mocked_discovery(
            navigation_error=DiscoveryNavigationError(
                "navigation_failed",
                "Private internal details",
            )
        )

        self.assertEqual(
            result.error.code,
            "navigation_failed",
        )

        self.assertNotIn(
            "Private internal details",
            result.model_dump_json(),
        )

    async def test_extraction_failure_cleanup(self):
        result = await self.run_mocked_discovery(
            extraction_error=RuntimeError(
                "Private extraction details"
            )
        )

        self.assertEqual(
            result.error.code,
            "extraction_failed",
        )

        self.assertNotIn(
            "Private extraction details",
            result.model_dump_json(),
        )

    async def test_screenshot_failure_cleanup(self):
        result = await self.run_mocked_discovery(
            screenshot_error=RuntimeError(
                "Screenshot failed"
            )
        )

        self.assertEqual(
            result.error.code,
            "browser_error",
        )

    async def test_final_navigation_validation(self):
        result = await self.run_mocked_discovery(
            navigation_blocked=True
        )

        self.assertEqual(
            result.error.code,
            "unauthorized_navigation",
        )

    async def test_timeout(self):
        import asyncio

        async def slow_navigation(*args, **kwargs):
            await asyncio.sleep(1)

        with patch(
            MODULE + ".DISCOVERY_TIMEOUT_SECONDS",
            0.05,
        ):
            result = await self.run_mocked_discovery(
                navigation_error=slow_navigation,
            )

        self.assertEqual(result.status, "error")
        self.assertIsNotNone(result.error)

        self.assertEqual(
            result.error.code,
            "browser_timeout",
        )

    async def test_busy_response(self):
        result = error_response(
            "discovery_busy"
        )

        self.assertEqual(
            result.status,
            "error",
        )

        self.assertEqual(
            result.error.code,
            "discovery_busy",
        )


if __name__ == "__main__":
    unittest.main()
