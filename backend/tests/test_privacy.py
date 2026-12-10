
import unittest

from app.core.privacy import (
    REDACTED,
    redact_text,
    redact_data,
    contains_detectable_secret,
)


class PrivacyTests(unittest.TestCase):

    def test_google_api_key_redacted(self):
        key = "AIza" + "A" * 35

        self.assertEqual(
            redact_text(key),
            REDACTED,
        )

    def test_bearer_token_redacted(self):
        self.assertEqual(
            redact_text(
                "Bearer example-token-123456"
            ),
            REDACTED,
        )

    def test_known_secret_redacted(self):
        secret = "synthetic-secret-value"

        self.assertEqual(
            redact_text(
                f"Value: {secret}",
                (secret,),
            ),
            f"Value: {REDACTED}",
        )

    def test_nested_data_redacted(self):
        key = "AIza" + "B" * 35

        result = redact_data({
            "evidence": [
                {"message": key}
            ]
        })

        self.assertEqual(
            result["evidence"][0]["message"],
            REDACTED,
        )

    def test_demo_credentials_preserved(self):
        value = {
            "email": "demo@example.com",
            "password": "Demo123!",
        }

        self.assertEqual(
            redact_data(value),
            value,
        )

    def test_secret_detection(self):
        key = "AIza" + "C" * 35

        self.assertTrue(
            contains_detectable_secret({
                "message": key
            })
        )

    def test_normal_data_unchanged(self):
        value = {
            "status": "PASSED",
            "expected": 200,
            "actual": 200,
        }

        self.assertFalse(
            contains_detectable_secret(value)
        )

    def test_original_data_not_modified(self):
        key = "AIza" + "D" * 35

        original = {"message": key}

        redact_data(original)

        self.assertEqual(
            original["message"],
            key,
        )


if __name__ == "__main__":
    unittest.main()
