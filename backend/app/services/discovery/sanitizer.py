import re
from typing import Any


SENSITIVE_PATTERNS = (
    re.compile(
        r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*"
    ),
    re.compile(
        r"\beyJ[A-Za-z0-9_-]+\."
        r"[A-Za-z0-9_-]+\."
        r"[A-Za-z0-9_-]+\b"
    ),
    re.compile(
        r"(?i)\b(?:password|passwd|secret|"
        r"api[_-]?key|access[_-]?token|"
        r"refresh[_-]?token)"
        r"\s*[:=]\s*"
        r"""["']?[^\s"',;<>]+"""
    ),
)


def sanitize_text(
    value: str,
    maximum: int = 6000,
) -> str:
    result = re.sub(
        r"[\x00-\x1f\x7f]",
        " ",
        value,
    )

    for pattern in SENSITIVE_PATTERNS:
        result = pattern.sub(
            "[REDACTED]",
            result,
        )

    return result[:maximum]


def sanitize_data(value: Any) -> Any:
    if isinstance(value, str):
        return sanitize_text(value)

    if isinstance(value, list):
        return [
            sanitize_data(item)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: sanitize_data(item)
            for key, item in value.items()
        }

    return value
