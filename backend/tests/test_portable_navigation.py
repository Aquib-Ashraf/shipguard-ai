
import unittest

from app.schemas.test_plan import validate_relative_path

from app.services.testing.navigation import (
    resolve_navigation_url,
    InvalidTestError,
)


class PortableNavigationTests(unittest.TestCase):

    def test_alias_is_valid_in_test_plan(self):
        validate_relative_path("@about")

    def test_buggy_about_destination(self):
        target = (
            "http://127.0.0.1:5173/demo/buggy"
        )

        self.assertEqual(
            resolve_navigation_url(target, "@about"),
            "http://127.0.0.1:5173/api/demo/buggy/about",
        )

    def test_fixed_about_destination(self):
        target = (
            "http://127.0.0.1:5173/demo/fixed"
        )

        self.assertEqual(
            resolve_navigation_url(target, "@about"),
            "http://127.0.0.1:5173/api/demo/fixed/about",
        )

    def test_cross_environment_navigation_rejected(self):
        target = (
            "http://127.0.0.1:5173/demo/fixed"
        )

        with self.assertRaises(InvalidTestError):
            resolve_navigation_url(
                target,
                "/api/demo/buggy/about",
            )

    def test_external_target_rejected(self):
        with self.assertRaises(InvalidTestError):
            resolve_navigation_url(
                "https://example.com",
                "@about",
            )

    def test_current_page_navigation_unchanged(self):
        target = (
            "http://127.0.0.1:5173/demo/buggy"
        )

        self.assertEqual(
            resolve_navigation_url(target, "."),
            target,
        )


if __name__ == "__main__":
    unittest.main()
