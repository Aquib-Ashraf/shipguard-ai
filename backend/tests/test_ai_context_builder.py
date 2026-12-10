import unittest

from app.services.ai.context_builder import (
    ContextBuildError,
    MAX_CONTEXT_BYTES,
    MAX_ELEMENTS,
    MAX_REQUIREMENTS_LENGTH,
    build_discovery_context,
    context_size,
    serialize_context,
)


def sample_discovery():
    return {
        "status": "success",
        "target_url": (
            "http://127.0.0.1:5173/demo/buggy"
        ),
        "page_title": "Example Store",
        "http_status": 200,
        "counts": {
            "buttons": 1,
            "inputs": 1,
        },
        "headings": [
            {
                "level": 1,
                "text": "Example Store",
            }
        ],
        "elements": [
            {
                "element_id": "element-1",
                "element_type": "input",
                "tag": "input",
                "input_type": "password",
                "test_id": "password-input",
                "visible": True,
                "required": True,
                "value": "private-password",
                "selector": {
                    "strategy": "testid",
                    "value": "password-input",
                    "verified": True,
                    "match_count": 1,
                },
            }
        ],
        "links": [
            {
                "text": "About",
                "href": "/api/demo/buggy/about",
            }
        ],
        "forms": [],
        "selects": [],
        "javascript_errors": [
            "private-error-message"
        ],
        "screenshot_url": "/private/screenshot.png",
        "truncated": False,
    }


class ContextBuilderTests(unittest.TestCase):

    def test_basic_context(self):
        context = build_discovery_context(
            sample_discovery()
        )

        self.assertEqual(
            context["website_data"]["page_title"],
            "Example Store",
        )

        self.assertEqual(
            context["website_data"]["http_status"],
            200,
        )

    def test_requirements_preserved(self):
        requirements = (
            "Incorrect passwords must be rejected."
        )

        context = build_discovery_context(
            sample_discovery(),
            requirements,
        )

        self.assertTrue(
            context["requirements_provided"]
        )

        self.assertEqual(
            context["user_requirements"],
            requirements,
        )

    def test_requirements_optional(self):
        context = build_discovery_context(
            sample_discovery()
        )

        self.assertFalse(
            context["requirements_provided"]
        )

    def test_blank_requirements(self):
        context = build_discovery_context(
            sample_discovery(),
            "   ",
        )

        self.assertFalse(
            context["requirements_provided"]
        )

    def test_selector_preserved(self):
        context = build_discovery_context(
            sample_discovery()
        )

        selector = context[
            "website_data"
        ]["elements"][0]["selector"]

        self.assertEqual(
            selector["strategy"],
            "testid",
        )

        self.assertEqual(
            selector["value"],
            "password-input",
        )

        self.assertTrue(selector["verified"])

    def test_sensitive_fields_excluded(self):
        context = build_discovery_context(
            sample_discovery()
        )

        serialized = serialize_context(context)

        self.assertNotIn(
            "private-password",
            serialized,
        )

        self.assertNotIn(
            "private-error-message",
            serialized,
        )

        self.assertNotIn(
            "/private/screenshot.png",
            serialized,
        )

    def test_website_marked_untrusted(self):
        context = build_discovery_context(
            sample_discovery()
        )

        self.assertEqual(
            context["website_data_trust"],
            "untrusted",
        )

    def test_hidden_elements_excluded(self):
        discovery = sample_discovery()

        discovery["elements"].append(
            {
                "text": "Hidden element",
                "visible": False,
            }
        )

        context = build_discovery_context(
            discovery
        )

        self.assertEqual(
            len(context["website_data"]["elements"]),
            1,
        )

    def test_same_origin_link(self):
        context = build_discovery_context(
            sample_discovery()
        )

        self.assertEqual(
            context["website_data"]["links"][0]["path"],
            "/api/demo/buggy/about",
        )

    def test_external_link_not_exported(self):
        discovery = sample_discovery()

        discovery["links"] = [
            {
                "text": "External website",
                "href": "https://example.com/private",
            }
        ]

        context = build_discovery_context(
            discovery
        )

        link = context["website_data"]["links"][0]

        self.assertNotIn("path", link)
        self.assertTrue(
            link["navigation_unverified"]
        )

    def test_query_string_not_exported(self):
        discovery = sample_discovery()

        discovery["links"] = [
            {
                "text": "Private link",
                "href": "/about?token=private-token",
            }
        ]

        context = build_discovery_context(
            discovery
        )

        self.assertNotIn(
            "private-token",
            serialize_context(context),
        )

    def test_element_limit(self):
        discovery = sample_discovery()

        discovery["elements"] = [
            {
                "element_id": f"element-{index}",
                "text": "Button",
                "visible": True,
            }
            for index in range(200)
        ]

        context = build_discovery_context(
            discovery
        )

        self.assertLessEqual(
            len(context["website_data"]["elements"]),
            MAX_ELEMENTS,
        )

        self.assertTrue(
            context["context_truncated"]
        )

    def test_context_byte_budget(self):
        discovery = sample_discovery()

        discovery["elements"] = [
            {
                "element_id": f"element-{index}",
                "text": "A" * 300,
                "accessible_label": "B" * 300,
                "parent_text": "C" * 300,
                "visible": True,
            }
            for index in range(100)
        ]

        context = build_discovery_context(
            discovery
        )

        self.assertLessEqual(
            context_size(context),
            MAX_CONTEXT_BYTES,
        )

        self.assertTrue(
            context["context_truncated"]
        )

    def test_oversized_requirements_rejected(self):
        with self.assertRaises(ContextBuildError):
            build_discovery_context(
                sample_discovery(),
                "A" * (MAX_REQUIREMENTS_LENGTH + 1),
            )

    def test_failed_discovery_rejected(self):
        discovery = sample_discovery()
        discovery["status"] = "error"

        with self.assertRaises(ContextBuildError):
            build_discovery_context(discovery)

    def test_missing_target_rejected(self):
        discovery = sample_discovery()
        del discovery["target_url"]

        with self.assertRaises(ContextBuildError):
            build_discovery_context(discovery)


if __name__ == "__main__":
    unittest.main()
