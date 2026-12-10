import asyncio
import sys

from typing import Literal

from pydantic import BaseModel

from app.services.ai.gemini_client import gemini_client
from app.services.ai.errors import AIPlanningError


class ConnectivityResponse(BaseModel):
    status: Literal["ok"]
    message: str


async def verify():
    print("=" * 65)
    print("SHIPGUARD AI - GEMINI CLIENT VERIFICATION")
    print("=" * 65)

    try:
        result = await gemini_client.generate(
            prompt=(
                "Return status 'ok' and message "
                "'ShipGuard AI client verified'."
            ),
            system_instruction=(
                "Return only the requested structured JSON."
            ),
            output_schema={
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["ok"],
                    },
                    "message": {
                        "type": "string",
                    },
                },
                "required": [
                    "status",
                    "message",
                ],
            },
        )

        validated = (
            ConnectivityResponse.model_validate_json(
                result.text
            )
        )

        print()
        print("Model:", result.model)
        print("Duration:", result.duration_ms, "ms")
        print()
        print("Validated response:")
        print(validated.model_dump_json(indent=2))

        print()
        print("Token usage:")
        print(
            "Input:",
            result.token_usage.input_tokens,
        )
        print(
            "Output:",
            result.token_usage.output_tokens,
        )
        print(
            "Thinking:",
            result.token_usage.thinking_tokens,
        )
        print(
            "Total:",
            result.token_usage.total_tokens,
        )

        print()
        print("PASS: Gemini client communication")
        print("PASS: Structured JSON generation")
        print("PASS: Pydantic response validation")
        print("SUCCESS: Gemini client verified")

        return 0

    except AIPlanningError as exc:
        print("ERROR:", exc.message)
        print("Error code:", exc.code)
        return 1

    except Exception as exc:
        print("ERROR type:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(verify()))
