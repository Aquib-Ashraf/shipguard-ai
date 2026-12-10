import unittest

from pydantic import ValidationError

from app.schemas.discovery import (
    DiscoveredElement,
    DiscoveryError,
    DiscoveryRequest,
    DiscoveryResponse,
    ElementSelector,
)


class DiscoverySchemaTests(unittest.TestCase):
    def test_valid_request(self):
        request = DiscoveryRequest(
            url="http://127.0.0.1:5173/demo/fixed"
        )

        self.assertTrue(request.url)

    def test_empty_request_rejected(self):
        with self.assertRaises(ValidationError):
            DiscoveryRequest(url="")

    def test_extra_request_fields_rejected(self):
        with self.assertRaises(ValidationError):
            DiscoveryRequest(
                url="http://127.0.0.1:5173/demo/fixed",
                script="unexpected code",
            )

    def test_success_response(self):
        response = DiscoveryResponse(
            status="success",
            target_url=(
                "http://127.0.0.1:5173/demo/fixed"
            ),
            http_status=200,
            duration_ms=100,
        )

        result = response.model_dump()

        self.assertEqual(
            result["status"],
            "success",
        )

        self.assertEqual(
            result["elements"],
            [],
        )

        self.assertIsNone(result["error"])

    def test_structured_error_response(self):
        response = DiscoveryResponse(
            status="error",
            target_url="",
            error=DiscoveryError(
                code="unauthorized_target",
                message="Target is not authorized.",
            ),
        )

        self.assertEqual(
            response.error.code,
            "unauthorized_target",
        )

    def test_structured_selector(self):
        selector = ElementSelector(
            strategy="testid",
            value="email-input",
            match_count=1,
            verified=True,
        )

        element = DiscoveredElement(
            element_id="element-1",
            element_type="input",
            tag="input",
            input_type="email",
            test_id="email-input",
            selector=selector,
        )

        self.assertEqual(
            element.selector.value,
            "email-input",
        )

    def test_password_value_not_serialized(self):
        element = DiscoveredElement(
            element_id="element-2",
            element_type="input",
            tag="input",
            input_type="password",
            test_id="password-input",
            value="SensitivePassword123!",
        )

        result = element.model_dump_json()

        self.assertNotIn(
            "SensitivePassword123!",
            result,
        )

    def test_negative_duration_rejected(self):
        with self.assertRaises(ValidationError):
            DiscoveryResponse(
                status="success",
                target_url="example",
                duration_ms=-1,
            )

    def test_invalid_http_status_rejected(self):
        with self.assertRaises(ValidationError):
            DiscoveryResponse(
                status="success",
                target_url="example",
                http_status=999,
            )


if __name__ == "__main__":
    unittest.main()
