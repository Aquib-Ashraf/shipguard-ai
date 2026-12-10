import asyncio
import time

from dataclasses import dataclass

import httpx

from google import genai
from google.genai import errors, types

from app.core.gemini_config import gemini_settings

from app.services.ai.errors import (
    AIPlanningError,
    GeminiConfigurationError,
    GeminiAuthenticationError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiRequestError,
    GeminiUnavailableError,
    GeminiInvalidResponseError,
)

from app.core.privacy import redact_text


MAX_RESPONSE_LENGTH = 250_000


@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    thinking_tokens: int | None = None


@dataclass(frozen=True)
class GeminiGeneration:
    text: str
    model: str
    duration_ms: int
    token_usage: TokenUsage


def map_api_error(exc: errors.APIError) -> AIPlanningError:
    code = getattr(exc, "code", None)

    if code in {401, 403}:
        return GeminiAuthenticationError()

    if code == 429:
        return GeminiRateLimitError()

    if code in {408, 504}:
        return GeminiTimeoutError()

    if isinstance(code, int) and code >= 500:
        return GeminiUnavailableError()

    return GeminiRequestError()


def extract_token_usage(response) -> TokenUsage:
    metadata = getattr(response, "usage_metadata", None)

    if metadata is None:
        return TokenUsage()

    return TokenUsage(
        input_tokens=getattr(
            metadata, "prompt_token_count", None
        ),
        output_tokens=getattr(
            metadata, "candidates_token_count", None
        ),
        total_tokens=getattr(
            metadata, "total_token_count", None
        ),
        thinking_tokens=getattr(
            metadata, "thoughts_token_count", None
        ),
    )


class GeminiClient:
    async def generate(
        self,
        *,
        prompt: str,
        system_instruction: str,
        output_schema: dict,
    ) -> GeminiGeneration:


        prompt = redact_text(prompt)
        system_instruction = redact_text(system_instruction)

        if not gemini_settings.is_configured:
            raise GeminiConfigurationError()

        started = time.perf_counter()

        api_key = (
            gemini_settings.gemini_api_key
            .get_secret_value()
        )

        model = gemini_settings.gemini_model

        timeout_ms = (
            gemini_settings.gemini_timeout_ms
        )

        try:
            async with asyncio.timeout(
                timeout_ms / 1000
            ):
                async with genai.Client(
                    api_key=api_key,
                    vertexai=False,
                    http_options=types.HttpOptions(
                        timeout=timeout_ms,
                        retry_options=types.HttpRetryOptions(
                            attempts=1
                        ),
                    ),
                ).aio as client:

                    response = await (
                        client.models.generate_content(
                            model=model,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                response_mime_type="application/json",
                                response_json_schema=output_schema,
                                max_output_tokens=(
                                    gemini_settings
                                    .gemini_max_output_tokens
                                ),
                            ),
                        )
                    )

            candidates = response.candidates or []

            if not candidates:
                raise GeminiInvalidResponseError()

            finish_reason = getattr(
                candidates[0],
                "finish_reason",
                None,
            )

            if finish_reason is not None:
                reason = getattr(
                    finish_reason,
                    "value",
                    str(finish_reason),
                )

                if reason != "STOP":
                    raise GeminiInvalidResponseError()

            text = response.text

            if (
                not isinstance(text, str)
                or not text.strip()
                or len(text) > MAX_RESPONSE_LENGTH
            ):
                raise GeminiInvalidResponseError()

            return GeminiGeneration(
                text=text,
                model=(
                    getattr(response, "model_version", None)
                    or model
                ),
                duration_ms=int(
                    (time.perf_counter() - started) * 1000
                ),
                token_usage=extract_token_usage(response),
            )

        except AIPlanningError:
            raise

        except (TimeoutError, httpx.TimeoutException):
            raise GeminiTimeoutError() from None

        except errors.APIError as exc:
            raise map_api_error(exc) from None

        except httpx.TransportError:
            raise GeminiUnavailableError() from None

        except Exception:
            raise GeminiRequestError() from None


gemini_client = GeminiClient()
