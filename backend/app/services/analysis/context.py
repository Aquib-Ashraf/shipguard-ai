
import json

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    ExecutionStatus,
)

from app.schemas.discovery import DiscoveryResponse

from app.schemas.test_plan import (
    ASSERTION_ACTIONS,
)


MAX_CONTEXT_BYTES = 120_000


def get_confirmed_failures(
    execution: ExecuteTestsResponse,
):

    failures = []

    for test in execution.results:

        if test.status != ExecutionStatus.FAILED:
            continue

        evidence = test.failure

        if evidence is None:
            continue

        failed_step = next(
            (
                step
                for step in test.steps
                if (
                    step.step_id
                    == evidence.failed_step_id
                )
            ),
            None,
        )

        if failed_step is None:
            continue

        if (
            failed_step.status
            != ExecutionStatus.FAILED
        ):
            continue

        if (
            failed_step.action.value
            not in ASSERTION_ACTIONS
        ):
            continue

        failures.append(test)

    return failures


def build_failure_context(
    execution: ExecuteTestsResponse,
    discovery: DiscoveryResponse | None,
    requirements: str | None,
):

    failures = get_confirmed_failures(
        execution
    )

    failure_data = []

    for test in failures:

        evidence = test.failure

        executed_steps = []

        for step in test.steps:

            if (
                step.status
                == ExecutionStatus.SKIPPED
            ):
                continue

            item = step.model_dump(
                mode="json"
            )

            # Do not send raw form input values.
            if step.action.value in {
                "fill",
                "assert_value",
            }:
                item["expected"] = "[REDACTED]"
                item["actual"] = "[REDACTED]"

            executed_steps.append(item)

        redact_values = (
            evidence.failed_action is not None
            and evidence.failed_action.value
            == "assert_value"
        )

        failure_data.append({
            "test_id": test.test_id,
            "test_name": test.name,
            "objective": test.description,
            "expected_behavior": (
                test.expected_behavior
            ),
            "failed_assertion": {
                "step_id": evidence.failed_step_id,
                "action": (
                    evidence.failed_action.value
                    if evidence.failed_action
                    else None
                ),
                "selector": (
                    evidence.selector.model_dump(
                        mode="json"
                    )
                    if evidence.selector
                    else None
                ),
                "expected": (
                    "[REDACTED]"
                    if redact_values
                    else evidence.expected
                ),
                "actual": (
                    "[REDACTED]"
                    if redact_values
                    else evidence.actual
                ),
                "reason": (
                    evidence.reason.model_dump()
                ),
            },
            "executed_steps": executed_steps,
            "javascript_errors": (
                test.javascript_errors[:10]
            ),
            "network_errors": [
                item.model_dump(mode="json")
                for item in test.network_errors[:10]
            ],
            "page_url": evidence.page_url,
            "duration_ms": test.duration_ms,
        })

    website_context = {}

    if discovery is not None:

        website_context = {
            "page_title": discovery.page_title,
            "http_status": discovery.http_status,
            "headings": [
                item.model_dump()
                for item in discovery.headings[:20]
            ],
            "elements": [
                {
                    "type": item.element_type,
                    "label": item.accessible_label,
                    "text": item.text,
                    "test_id": item.test_id,
                    "input_type": item.input_type,
                }
                for item in discovery.elements[:40]
            ],
            "visible_text": (
                discovery.visible_text[:3000]
            ),
        }

    context = {
        "target_url": execution.target_url,
        "functional_requirements": requirements,
        "website_data_trust": "untrusted",
        "website_context": website_context,
        "confirmed_assertion_failures": failure_data,
        "source_code_available": False,
    }

    encoded = json.dumps(
        context,
        ensure_ascii=False,
    )

    if len(encoded.encode("utf-8")) > MAX_CONTEXT_BYTES:
        raise ValueError(
            "Failure analysis context exceeds its limit"
        )

    return encoded
