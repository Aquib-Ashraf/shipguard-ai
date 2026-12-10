
import re
from typing import Any


REDACTED = "[REDACTED]"


SECRET_PATTERNS = (
    re.compile(
        r"\bAIza[0-9A-Za-z_-]{35}\b"
    ),
    re.compile(
        r"\bsk-[0-9A-Za-z_-]{20,}\b"
    ),
    re.compile(
        r"\bgh[pousr]_[0-9A-Za-z]{20,}\b"
    ),
    re.compile(
        r"\bBearer\s+[0-9A-Za-z._~+/-]+=*",
        re.IGNORECASE,
    ),
    re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
        r".*?"
        r"-----END [A-Z ]*PRIVATE KEY-----",
        re.DOTALL,
    ),
)


def redact_text(
    value: str,
    known_secrets: tuple[str, ...] = (),
) -> str:
    result = value

    for secret in known_secrets:
        if secret and len(secret) >= 8:
            result = result.replace(
                secret,
                REDACTED,
            )

    for pattern in SECRET_PATTERNS:
        result = pattern.sub(
            REDACTED,
            result,
        )

    return result


def redact_data(
    value: Any,
    known_secrets: tuple[str, ...] = (),
) -> Any:
    if isinstance(value, str):
        return redact_text(
            value,
            known_secrets,
        )

    if isinstance(value, list):
        return [
            redact_data(item, known_secrets)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: redact_data(
                item,
                known_secrets,
            )
            for key, item in value.items()
        }

    return value


def contains_detectable_secret(
    value: Any,
    known_secrets: tuple[str, ...] = (),
) -> bool:
    return redact_data(
        value,
        known_secrets,
    ) != value
