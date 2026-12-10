from app.core.privacy import redact_data


def sanitize_public_report(value):
    if isinstance(value, list):
        return [
            sanitize_public_report(item)
            for item in value
        ]

    if not isinstance(value, dict):
        return redact_data(value)

    result = {
        key: sanitize_public_report(item)
        for key, item in value.items()
    }

    action = value.get("action") or value.get("failed_action")

    if action in {"fill", "assert_value"}:
        for key in ("value", "expected", "actual"):
            if key in result and result[key] is not None:
                result[key] = "[REDACTED]"

    return result
