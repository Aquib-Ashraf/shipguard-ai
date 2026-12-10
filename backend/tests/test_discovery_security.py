import unittest
from dataclasses import replace
from unittest.mock import patch

from app.core.discovery_config import (
    discovery_settings,
)

from app.services.discovery.security import (
    DiscoverySecurityError,
    validate_target_url,
)


class DiscoverySecurityTests(unittest.TestCase):
    def setUp(self):
        settings = replace(
            discovery_settings,
            allowed_origins=frozenset({
                "http://127.0.0.1:5173",
                "http://127.0.0.1:4173",
            }),
        )

        patcher = patch(
            "app.services.discovery.security."
            "discovery_settings",
            settings,
        )

        patcher.start()
        self.addCleanup(patcher.stop)

    def assert_rejected(
        self,
        url,
        expected_code=None,
    ):
        with self.assertRaises(
            DiscoverySecurityError
        ) as context:
            validate_target_url(url)

        if expected_code:
            self.assertEqual(
                context.exception.code,
                expected_code,
            )

    def test_authorized_development_targets(self):
        for version in ("buggy", "fixed"):
            url = (
                f"http://127.0.0.1:5173/demo/{version}"
            )

            with self.subTest(url=url):
                self.assertEqual(
                    validate_target_url(url),
                    url,
                )

    def test_authorized_preview_targets(self):
        for version in ("buggy", "fixed"):
            url = (
                f"http://127.0.0.1:4173/demo/{version}"
            )

            with self.subTest(url=url):
                self.assertEqual(
                    validate_target_url(url),
                    url,
                )

    def test_external_origins_rejected(self):
        for url in (
            "https://example.com/demo/fixed",
            "https://google.com",
            "http://192.168.1.1/demo/fixed",
            "http://169.254.169.254/demo/fixed",
        ):
            with self.subTest(url=url):
                self.assert_rejected(
                    url,
                    "unauthorized_target",
                )

    def test_unauthorized_local_ports(self):
        for port in (8000, 3000, 22, 9999):
            with self.subTest(port=port):
                self.assert_rejected(
                    f"http://127.0.0.1:{port}/demo/fixed",
                    "unauthorized_target",
                )

    def test_unauthorized_paths(self):
        for path in (
            "/",
            "/docs",
            "/api/health",
            "/api/browser-check",
            "/demo/unknown",
            "/demo/fixed/",
            "/demo/fixed/extra",
            "/demo/fixed/../buggy",
        ):
            with self.subTest(path=path):
                self.assert_rejected(
                    f"http://127.0.0.1:5173{path}",
                    "unauthorized_target",
                )

    def test_unsupported_schemes(self):
        for url in (
            "file:///etc/passwd",
            "javascript:alert(1)",
            "ftp://127.0.0.1/demo/fixed",
            "data:text/html,hello",
        ):
            with self.subTest(url=url):
                self.assert_rejected(
                    url,
                    "invalid_url",
                )

    def test_embedded_credentials(self):
        for url in (
            "http://user:pass@127.0.0.1:5173/demo/fixed",
            "http://127.0.0.1:5173@evil.example/demo/fixed",
        ):
            with self.subTest(url=url):
                self.assert_rejected(
                    url,
                    "invalid_url",
                )

    def test_query_and_fragment_rejected(self):
        base = (
            "http://127.0.0.1:5173/demo/fixed"
        )

        for suffix in (
            "?next=https://example.com",
            "#section",
            "?",
            "#",
        ):
            with self.subTest(suffix=suffix):
                self.assert_rejected(
                    base + suffix,
                    "unauthorized_target",
                )

    def test_encoded_paths_rejected(self):
        for path in (
            "/demo/%66ixed",
            "/demo%2ffixed",
            "/demo/fixed%2f",
        ):
            with self.subTest(path=path):
                self.assert_rejected(
                    f"http://127.0.0.1:5173{path}",
                    "unauthorized_target",
                )

    def test_alternative_hostnames_rejected(self):
        for host in (
            "localhost",
            "127.1",
            "2130706433",
            "127.0.0.1.evil.example",
            "[::1]",
        ):
            with self.subTest(host=host):
                self.assert_rejected(
                    f"http://{host}:5173/demo/fixed",
                    "unauthorized_target",
                )

    def test_malformed_urls(self):
        for url in (
            "",
            "not-a-url",
            "http://",
            "http://127.0.0.1:abc/demo/fixed",
            "http://127.0.0.1:99999/demo/fixed",
            " http://127.0.0.1:5173/demo/fixed",
            "http://127.0.0.1:5173/demo/fixed\n",
            "http://127.0.0.1:5173\\demo\\fixed",
        ):
            with self.subTest(url=url):
                self.assert_rejected(
                    url,
                    "invalid_url",
                )

    def test_oversized_url(self):
        self.assert_rejected(
            "http://127.0.0.1:5173/" + "a" * 3000,
            "invalid_url",
        )


if __name__ == "__main__":
    unittest.main()
