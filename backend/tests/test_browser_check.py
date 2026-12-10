from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import app.services.browser_check as check

from app.core.browser_config import SCREENSHOT_DIR
from app.services.browser import (
    BrowserServiceError,
    browser_service,
)


class BrowserCheckTests(IsolatedAsyncioTestCase):

    async def test_successful_browser_check(self):
        result = await check.run_browser_check()

        self.assertEqual(result.status, "passed")
        self.assertEqual(len(result.assertions), 5)

        self.assertTrue(
            all(item.passed for item in result.assertions)
        )

        self.assertGreater(result.duration_ms, 0)
        self.assertTrue(result.browser_version)
        self.assertEqual(result.javascript_errors, [])
        self.assertIsNone(result.error)

        self.assertEqual(
            result.page_title,
            "ShipGuard AI Browser Check",
        )

        self.assertEqual(
            result.page_heading,
            "Browser Automation Check",
        )

        self.assertIsNotNone(result.screenshot_url)

        filename = result.screenshot_url.rsplit("/", 1)[-1]
        screenshot = SCREENSHOT_DIR / filename

        self.assertTrue(screenshot.is_file())

        self.assertTrue(
            screenshot.read_bytes().startswith(
                b"\x89PNG\r\n\x1a\n"
            )
        )

    async def test_incorrect_result_is_detected(self):
        html = check.FIXTURE_PATH.read_text(
            encoding="utf-8"
        )

        modified_html = html.replace(
            "Interaction successful: ",
            "Incorrect interaction: ",
        )

        self.assertNotEqual(html, modified_html)

        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "incorrect.html"

            fixture.write_text(
                modified_html,
                encoding="utf-8",
            )

            with patch.object(
                check,
                "FIXTURE_PATH",
                fixture,
            ):
                result = await check.run_browser_check()

        self.assertEqual(result.status, "failed")

        failures = [
            item for item in result.assertions
            if not item.passed
        ]

        self.assertEqual(len(failures), 1)

        self.assertEqual(
            failures[0].name,
            "Updated result message",
        )

        self.assertEqual(
            failures[0].actual,
            "Incorrect interaction: ShipGuard AI",
        )

        self.assertIsNotNone(result.screenshot_url)

    async def test_javascript_error_is_detected(self):
        html = check.FIXTURE_PATH.read_text(
            encoding="utf-8"
        )

        modified_html = html.replace(
            "</body>",
            """
            <script>
                throw new Error(
                    "Controlled ShipGuard runtime error"
                );
            </script>
            </body>
            """,
        )

        self.assertNotEqual(html, modified_html)

        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "js_error.html"

            fixture.write_text(
                modified_html,
                encoding="utf-8",
            )

            with patch.object(
                check,
                "FIXTURE_PATH",
                fixture,
            ):
                result = await check.run_browser_check()

        self.assertEqual(result.status, "failed")

        self.assertTrue(
            any(
                "Controlled ShipGuard runtime error" in error
                for error in result.javascript_errors
            )
        )

        self.assertEqual(len(result.assertions), 5)

        self.assertTrue(
            all(item.passed for item in result.assertions)
        )

        self.assertIsNotNone(result.screenshot_url)

    async def test_missing_fixture_is_handled(self):
        with TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.html"

            with patch.object(
                check,
                "FIXTURE_PATH",
                missing,
            ):
                with self.assertLogs(
                    check.logger,
                    level="ERROR",
                ):
                    result = await check.run_browser_check()

        self.assertEqual(result.status, "error")
        self.assertIsNotNone(result.error)
        self.assertIsNone(result.screenshot_url)
        self.assertEqual(result.assertions, [])

    async def test_browser_launch_failure_is_handled(self):
        with patch.object(
            check.browser_service,
            "session",
            side_effect=BrowserServiceError(
                "Simulated browser launch failure"
            ),
        ):
            with self.assertLogs(
                check.logger,
                level="ERROR",
            ):
                result = await check.run_browser_check()

        self.assertEqual(result.status, "error")
        self.assertIsNotNone(result.error)
        self.assertIsNone(result.screenshot_url)

    async def test_repeated_executions(self):
        screenshots = set()

        for _ in range(3):
            result = await check.run_browser_check()

            self.assertEqual(result.status, "passed")
            self.assertIsNotNone(result.screenshot_url)

            screenshots.add(result.screenshot_url)

        self.assertEqual(len(screenshots), 3)

    async def test_browser_cleanup_after_success(self):
        async with browser_service.session() as session:
            page = session.page
            browser = page.context.browser

            self.assertIsNotNone(browser)
            self.assertTrue(browser.is_connected())

            await page.set_content(
                "<h1>Cleanup test</h1>"
            )

            self.assertFalse(page.is_closed())

        self.assertTrue(page.is_closed())
        self.assertFalse(browser.is_connected())

    async def test_browser_cleanup_after_failure(self):
        page = None
        browser = None

        with self.assertLogs(
            "app.services.browser",
            level="ERROR",
        ):
            with self.assertRaises(BrowserServiceError):
                async with browser_service.session() as session:
                    page = session.page
                    browser = page.context.browser

                    await page.set_content(
                        "<h1>Failure cleanup test</h1>"
                    )

                    raise RuntimeError(
                        "Intentional execution failure"
                    )

        self.assertIsNotNone(page)
        self.assertIsNotNone(browser)
        self.assertTrue(page.is_closed())
        self.assertFalse(browser.is_connected())

    async def test_context_isolation(self):
        async with browser_service.session() as first:
            await first.page.context.add_cookies([
                {
                    "name": "shipguard_session",
                    "value": "isolated-test",
                    "url": "https://shipguard.invalid",
                }
            ])

            cookies = await first.page.context.cookies()

            self.assertTrue(
                any(
                    cookie["name"] == "shipguard_session"
                    for cookie in cookies
                )
            )

        async with browser_service.session() as second:
            cookies = await second.page.context.cookies()

            self.assertFalse(
                any(
                    cookie["name"] == "shipguard_session"
                    for cookie in cookies
                )
            )


if __name__ == "__main__":
    import unittest

    unittest.main()
