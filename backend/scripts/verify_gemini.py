import asyncio
import sys

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from app.core.gemini_config import gemini_settings


class ConnectivityResponse(BaseModel):
    status: str
    message: str


async def verify() -> int:
    print("=" * 65)
    print("SHIPGUARD AI - GEMINI CONNECTIVITY CHECK")
    print("=" * 65)

    print("Model:", gemini_settings.gemini_model)

    if not gemini_settings.is_configured:
        print("ERROR: Gemini API key is missing")
        return 1

    print("API key configured: Yes")

    try:
        async with genai.Client(
            api_key=(
                gemini_settings.gemini_api_key
                .get_secret_value()
            ),
            vertexai=False,
            http_options=types.HttpOptions(
                timeout=gemini_settings.gemini_timeout_ms,
                retry_options=types.HttpRetryOptions(
                    attempts=1
                ),
            ),
        ).aio as client:

            print("Sending structured generation request...")

            response = await asyncio.wait_for(
                client.models.generate_content(
                    model=gemini_settings.gemini_model,
                    contents=(
                        "Return status 'ok' and message "
                        "'ShipGuard AI connectivity verified'."
                    ),
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=ConnectivityResponse,
                    ),
                ),
                timeout=(
                    gemini_settings.gemini_timeout_ms / 1000
                ),
            )

            if not response.text:
                print("ERROR: Gemini returned an empty response")
                return 1

            result = ConnectivityResponse.model_validate_json(
                response.text
            )

            if result.status != "ok":
                print("ERROR: Unexpected response status")
                return 1

            print(result.model_dump_json(indent=2))

            usage = response.usage_metadata

            if usage is not None:
                print(
                    "Input tokens:",
                    usage.prompt_token_count,
                )
                print(
                    "Output tokens:",
                    usage.candidates_token_count,
                )
                print(
                    "Total tokens:",
                    usage.total_token_count,
                )

            print("PASS: Structured JSON generation")
            print("PASS: Pydantic response validation")
            print("SUCCESS: Gemini connectivity verified")

            return 0

    except errors.APIError as exc:
        code = exc.code

        if code in (401, 403):
            print("ERROR: Gemini authentication or access failed")
        elif code == 429:
            print("ERROR: Gemini rate limit or quota exceeded")
        elif code == 400:
            print("ERROR: Gemini rejected the request")
        elif code == 404:
            print("ERROR: Gemini model or endpoint unavailable")
        else:
            print("ERROR: Gemini API request failed")

        print("HTTP status:", code)
        return 1

    except TimeoutError:
        print("ERROR: Gemini request timed out")
        return 1

    except ValidationError:
        print("ERROR: Invalid structured response")
        return 1

    except Exception as exc:
        print("ERROR: Gemini connectivity check failed")
        print("Error type:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(verify()))
