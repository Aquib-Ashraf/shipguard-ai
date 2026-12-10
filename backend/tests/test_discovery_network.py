import unittest

from app.services.discovery.network import (
    is_allowed_request,
)


ORIGIN = "http://127.0.0.1:5173"
TARGET = ORIGIN + "/demo/fixed"


class DiscoveryNetworkTests(unittest.TestCase):
    def allowed(
        self,
        url,
        resource_type="script",
        method="GET",
    ):
        return is_allowed_request(
            url,
            method,
            resource_type,
            TARGET,
        )

    def test_target_document_allowed(self):
        self.assertTrue(
            self.allowed(TARGET, "document")
        )

    def test_other_document_rejected(self):
        self.assertFalse(
            self.allowed(
                ORIGIN + "/demo/buggy",
                "document",
            )
        )

    def test_external_origin_rejected(self):
        self.assertFalse(
            self.allowed(
                "https://example.com/script.js"
            )
        )

    def test_other_local_origin_rejected(self):
        self.assertFalse(
            self.allowed(
                "http://127.0.0.1:8000/api/health",
                "fetch",
            )
        )

    def test_vite_client_allowed(self):
        self.assertTrue(
            self.allowed(
                ORIGIN + "/@vite/client"
            )
        )

    def test_react_refresh_allowed(self):
        self.assertTrue(
            self.allowed(
                ORIGIN + "/@react-refresh"
            )
        )

    def test_source_assets_allowed(self):
        for path in (
            "/src/main.jsx",
            "/src/demo/DemoShop.jsx",
            "/src/index.css",
        ):
            with self.subTest(path=path):
                self.assertTrue(
                    self.allowed(ORIGIN + path)
                )

    def test_vite_dependency_allowed(self):
        self.assertTrue(
            self.allowed(
                ORIGIN
                + "/node_modules/.vite/deps/react.js"
                + "?v=abc123"
            )
        )

    def test_production_asset_allowed(self):
        self.assertTrue(
            self.allowed(
                ORIGIN + "/assets/index-Abc123.js"
            )
        )

    def test_demo_api_allowed(self):
        self.assertTrue(
            self.allowed(
                ORIGIN + "/api/demo/fixed/about",
                "fetch",
            )
        )

    def test_about_document_not_crawled(self):
        self.assertFalse(
            self.allowed(
                ORIGIN + "/api/demo/fixed/about",
                "document",
            )
        )

    def test_unrelated_api_rejected(self):
        for path in (
            "/api/health",
            "/api/browser-check",
            "/api/discover",
            "/docs",
            "/openapi.json",
        ):
            with self.subTest(path=path):
                self.assertFalse(
                    self.allowed(
                        ORIGIN + path,
                        "fetch",
                    )
                )

    def test_mutation_methods_rejected(self):
        for method in (
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        ):
            with self.subTest(method=method):
                self.assertFalse(
                    self.allowed(
                        TARGET,
                        "document",
                        method,
                    )
                )

    def test_encoded_paths_rejected(self):
        self.assertFalse(
            self.allowed(
                ORIGIN + "/src/%2e%2e/.env"
            )
        )

    def test_sensitive_files_rejected(self):
        for path in (
            "/.env",
            "/@fs/etc/passwd",
            "/src/../.env",
            "/package.json",
            "/src/.env",
        ):
            with self.subTest(path=path):
                self.assertFalse(
                    self.allowed(ORIGIN + path)
                )

    def test_unapproved_query_rejected(self):
        self.assertFalse(
            self.allowed(
                ORIGIN + "/src/main.jsx?secret=123"
            )
        )

    def test_unsupported_scheme_rejected(self):
        self.assertFalse(
            self.allowed("file:///etc/passwd")
        )

    def test_embedded_credentials_rejected(self):
        self.assertFalse(
            self.allowed(
                "http://user:pass@127.0.0.1:5173"
                "/src/main.jsx"
            )
        )


if __name__ == "__main__":
    unittest.main()
