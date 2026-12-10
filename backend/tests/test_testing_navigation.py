import unittest

from app.services.discovery.network import (
    is_allowed_request,
)

from app.services.testing.errors import (
    InvalidTestError,
)

from app.services.testing.navigation import (
    resolve_navigation_url,
)


ORIGIN = "http://127.0.0.1:5173"

BUGGY = ORIGIN + "/demo/buggy"
FIXED = ORIGIN + "/demo/fixed"

BUGGY_ABOUT = ORIGIN + "/api/demo/buggy/about"
FIXED_ABOUT = ORIGIN + "/api/demo/fixed/about"


class TestingNavigationTests(unittest.TestCase):

    def test_original_discovery_policy(self):

        self.assertTrue(
            is_allowed_request(
                BUGGY,
                "GET",
                "document",
                BUGGY,
            )
        )

        self.assertFalse(
            is_allowed_request(
                BUGGY_ABOUT,
                "GET",
                "document",
                BUGGY,
            )
        )

    def test_testing_about_navigation(self):

        for target, about in [
            (BUGGY, BUGGY_ABOUT),
            (FIXED, FIXED_ABOUT),
        ]:

            self.assertTrue(
                is_allowed_request(
                    about,
                    "GET",
                    "document",
                    target,
                    allow_test_navigation=True,
                )
            )

    def test_cross_version_navigation_blocked(self):

        for url in [FIXED, FIXED_ABOUT]:

            self.assertFalse(
                is_allowed_request(
                    url,
                    "GET",
                    "document",
                    BUGGY,
                    allow_test_navigation=True,
                )
            )

    def test_external_navigation_blocked(self):

        self.assertFalse(
            is_allowed_request(
                "https://example.com",
                "GET",
                "document",
                BUGGY,
                allow_test_navigation=True,
            )
        )

    def test_post_navigation_blocked(self):

        self.assertFalse(
            is_allowed_request(
                BUGGY_ABOUT,
                "POST",
                "document",
                BUGGY,
                allow_test_navigation=True,
            )
        )

    def test_internal_api_blocked(self):

        self.assertFalse(
            is_allowed_request(
                ORIGIN + "/api/health",
                "GET",
                "document",
                BUGGY,
                allow_test_navigation=True,
            )
        )

    def test_relative_home_navigation(self):

        self.assertEqual(
            resolve_navigation_url(BUGGY, "."),
            BUGGY,
        )

        self.assertEqual(
            resolve_navigation_url(FIXED, "./"),
            FIXED,
        )

    def test_relative_about_navigation(self):

        self.assertEqual(
            resolve_navigation_url(
                BUGGY,
                "/api/demo/buggy/about",
            ),
            BUGGY_ABOUT,
        )

    def test_unauthorized_destinations(self):

        destinations = [
            "https://example.com",
            "file:///etc/passwd",
            "javascript:alert(1)",
            "//example.com",
            "/demo/fixed",
            "/api/demo/fixed/about",
            "/api/health",
            "/api/discover",
            "/api/demo/buggy/about?x=1",
            "/api/demo/buggy/about#fragment",
            "../fixed",
            "/demo/%62uggy",
        ]

        for destination in destinations:

            with self.subTest(destination=destination):

                with self.assertRaises(InvalidTestError):

                    resolve_navigation_url(
                        BUGGY,
                        destination,
                    )

    def test_required_assets_remain_allowed(self):

        self.assertTrue(
            is_allowed_request(
                ORIGIN + "/src/main.jsx",
                "GET",
                "script",
                BUGGY,
                allow_test_navigation=True,
            )
        )


if __name__ == "__main__":
    unittest.main()
