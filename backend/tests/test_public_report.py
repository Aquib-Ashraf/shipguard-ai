from copy import deepcopy

from app.core.public_report import sanitize_public_report


def test_fill_values_are_redacted():
    source = {
        "action": "fill",
        "value": "example-password",
        "actual": "example-password",
    }

    result = sanitize_public_report(source)

    assert result["value"] == "[REDACTED]"
    assert result["actual"] == "[REDACTED]"


def test_assert_value_evidence_is_redacted():
    result = sanitize_public_report({
        "failed_action": "assert_value",
        "expected": "private-value",
        "actual": "different-value",
    })

    assert result["expected"] == "[REDACTED]"
    assert result["actual"] == "[REDACTED]"


def test_nested_report_is_sanitized():
    result = sanitize_public_report({
        "execution": {
            "results": [{
                "steps": [{
                    "action": "fill",
                    "actual": "private-value",
                }]
            }]
        }
    })

    assert (
        result["execution"]["results"][0]
        ["steps"][0]["actual"]
        == "[REDACTED]"
    )


def test_original_report_is_unchanged():
    source = {
        "action": "fill",
        "value": "example-value",
    }

    original = deepcopy(source)

    sanitize_public_report(source)

    assert source == original


def test_normal_assertion_evidence_is_preserved():
    source = {
        "action": "assert_text",
        "expected": "500",
        "actual": "1000",
    }

    assert sanitize_public_report(source) == source
