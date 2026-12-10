import unittest

from types import SimpleNamespace
from unittest.mock import (
    AsyncMock,
    MagicMock,
    patch,
)

from pydantic import SecretStr

from app.services.ai.errors import (
    GeminiConfigurationError,
    GeminiAuthenticationError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiRequestError,
    GeminiUnavailableError,
    GeminiInvalidResponseError,
)

from app.services.ai.gemini_client import (
    GeminiClient,
    extract_token_usage,
    map_api_error,
)


MODULE = "app.services.ai.gemini_client"


class GeminiErrorTests(unittest.TestCase):

    def test_authentication_401(self):
        result = map_api_error(
            SimpleNamespace(code=401)
        )
        self.assertIsInstance(
            result, GeminiAuthenticationError
        )

    def test_authentication_403(self):
        result = map_api_error(
            SimpleNamespace(code=403)
        )
        self.assertIsInstance(
            result, GeminiAuthenticationError
        )

    def test_rate_limit(self):
        result = map_api_error(
            SimpleNamespace(code=429)
        )
        self.assertIsInstance(
            result, GeminiRateLimitError
        )

    def test_timeout(self):
        result = map_api_error(
            SimpleNamespace(code=504)
        )
        self.assertIsInstance(
            result, GeminiTimeoutError
        )

    def test_provider_unavailable(self):
        result = map_api_error(
            SimpleNamespace(code=503)
        )
        self.assertIsInstance(
            result, GeminiUnavailableError
        )

    def test_invalid_request(self):
        result = map_api_error(
            SimpleNamespace(code=400)
        )
        self.assertIsInstance(
            result, GeminiRequestError
        )

    def test_missing_usage_metadata(self):
        usage = extract_token_usage(
            SimpleNamespace(usage_metadata=None)
        )
        self.assertIsNone(usage.total_tokens)

    def test_token_usage(self):
        response = SimpleNamespace(
            usage_metadata=SimpleNamespace(
                prompt_token_count=100,
                candidates_token_count=200,
                total_token_count=350,
                thoughts_token_count=50,
            )
        )

        usage = extract_token_usage(response)

        self.assertEqual(usage.input_tokens, 100)
        self.assertEqual(usage.output_tokens, 200)
        self.assertEqual(usage.total_tokens, 350)
        self.assertEqual(usage.thinking_tokens, 50)


class GeminiGenerationTests(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):
        self.settings = SimpleNamespace(
            is_configured=True,
            gemini_api_key=SecretStr("mock-key"),
            gemini_model="mock-flash-model",
            gemini_timeout_ms=60000,
            gemini_max_output_tokens=8192,
        )

        self.response = SimpleNamespace(
            text='{"status":"ok"}',
            model_version="mock-flash-model",
            candidates=[
                SimpleNamespace(
                    finish_reason="STOP"
                )
            ],
            usage_metadata=None,
        )

    async def generate(self, response=None, error=None):
        mock_client = MagicMock()
        mock_async_client = MagicMock()

        mock_async_client.models.generate_content = (
            AsyncMock(
                return_value=(
                    response
                    if response is not None
                    else self.response
                ),
                side_effect=error,
            )
        )

        mock_client.aio.__aenter__ = AsyncMock(
            return_value=mock_async_client
        )

        mock_client.aio.__aexit__ = AsyncMock(
            return_value=False
        )

        with patch(
            f"{MODULE}.gemini_settings",
            self.settings,
        ), patch(
            f"{MODULE}.genai.Client",
            return_value=mock_client,
        ):
            return await GeminiClient().generate(
                prompt="Generate JSON.",
                system_instruction="Return JSON.",
                output_schema={
                    "type": "object",
                    "properties": {
                        "status": {"type": "string"}
                    },
                    "required": ["status"],
                },
            )

    async def test_successful_generation(self):
        result = await self.generate()

        self.assertEqual(
            result.text,
            '{"status":"ok"}',
        )

        self.assertEqual(
            result.model,
            "mock-flash-model",
        )

        self.assertGreaterEqual(
            result.duration_ms,
            0,
        )

    async def test_missing_credentials(self):
        self.settings.is_configured = False

        with self.assertRaises(
            GeminiConfigurationError
        ):
            await self.generate()

    async def test_empty_response(self):
        self.response.text = ""

        with self.assertRaises(
            GeminiInvalidResponseError
        ):
            await self.generate()

    async def test_missing_candidates(self):
        self.response.candidates = []

        with self.assertRaises(
            GeminiInvalidResponseError
        ):
            await self.generate()

    async def test_truncated_response(self):
        self.response.candidates[0].finish_reason = (
            "MAX_TOKENS"
        )

        with self.assertRaises(
            GeminiInvalidResponseError
        ):
            await self.generate()

    async def test_oversized_response(self):
        self.response.text = "x" * 250001

        with self.assertRaises(
            GeminiInvalidResponseError
        ):
            await self.generate()

    async def test_request_timeout(self):
        with self.assertRaises(
            GeminiTimeoutError
        ):
            await self.generate(
                error=TimeoutError()
            )

    async def test_sensitive_error_not_exposed(self):
        with self.assertRaises(
            GeminiRequestError
        ) as result:
            await self.generate(
                error=RuntimeError(
                    "Sensitive internal mock-key"
                )
            )

        self.assertNotIn(
            "mock-key",
            str(result.exception),
        )


if __name__ == "__main__":
    unittest.main()
