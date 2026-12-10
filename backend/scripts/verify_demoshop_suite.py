import asyncio
import re

import httpx

from app.schemas.test_plan import TestPlan

from app.schemas.test_execution import (
    ExecuteTestsResponse,
    ExecutionStatus,
)


API = "http://127.0.0.1:8000"

ORIGIN = "http://127.0.0.1:5173"


EXPECTED_FAILURES = {
    "TC-004": {
        "step_id": "verify-no-login",
        "expected": False,
        "actual": True,
    },
    "TC-005": {
        "step_id": "verify-count",
        "expected": 1,
        "actual": 4,
    },
    "TC-007": {
        "step_id": "verify-total",
        "expected": "₹1000",
        "actual": "₹500",
    },
    "TC-008": {
        "step_id": "verify-http",
        "expected": 200,
        "actual": 404,
    },
}


async def verify_screenshot(client, url):

    assert url is not None

    assert re.fullmatch(
        r"/artifacts/screenshots/"
        r"test-failure-[A-Za-z0-9-]+\.png",
        url,
    ), url

    response = await client.get(API + url)

    assert response.status_code == 200

    assert response.headers.get(
        "content-type", ""
    ).startswith("image/png")

    assert response.content.startswith(
        b"\x89PNG\r\n\x1a\n"
    )

    print("    Screenshot verified:", url)


async def run_suite(
    client,
    plan,
    version,
):

    target = f"{ORIGIN}/demo/{version}"

    print("\n" + "=" * 65)
    print("TARGET:", target)
    print("=" * 65)

    response = await client.post(
        f"{API}/api/execute-tests",
        json={
            "url": target,
            "plan": plan.model_dump(mode="json"),
        },
    )

    assert response.status_code == 200, (
        response.status_code,
        response.text[:1000],
    )

    result = ExecuteTestsResponse.model_validate(
        response.json()
    )

    assert result.error is None, result.error

    assert result.target_url == target

    assert result.plan_id == plan.plan_id

    assert result.summary.total == 8

    assert result.summary.invalid == 0
    assert result.summary.errors == 0
    assert result.summary.inconclusive == 0
    assert result.summary.skipped == 0

    actual_failures = set()

    screenshots = set()

    for test in result.results:

        print(
            f"{test.status.value:12} "
            f"{test.test_id} "
            f"{test.name}"
        )

        print(
            f"    Duration: {test.duration_ms} ms"
        )

        if test.status == ExecutionStatus.PASSED:

            assert test.failure is None

            assert all(
                step.status == ExecutionStatus.PASSED
                for step in test.steps
            )

            continue

        assert test.status == ExecutionStatus.FAILED

        actual_failures.add(test.test_id)

        failure = test.failure

        assert failure is not None

        print(
            "    Failed step:",
            failure.failed_step_id,
        )

        print(
            "    Expected:",
            failure.expected,
        )

        print(
            "    Actual:",
            failure.actual,
        )

        print(
            "    Reason:",
            failure.reason.code,
        )

        assert test.test_id in EXPECTED_FAILURES

        expected = EXPECTED_FAILURES[test.test_id]

        assert failure.failed_step_id == (
            expected["step_id"]
        )

        assert failure.expected == (
            expected["expected"]
        )

        assert failure.actual == (
            expected["actual"]
        )

        assert failure.reason.code == (
            "assertion_failed"
        )

        await verify_screenshot(
            client,
            failure.screenshot_url,
        )

        assert failure.screenshot_url not in screenshots

        screenshots.add(failure.screenshot_url)

        if test.test_id in {"TC-004", "TC-005"}:

            assert test.steps[-1].status == (
                ExecutionStatus.SKIPPED
            )

        if test.test_id == "TC-008":

            assert any(
                error.status == 404
                and error.resource_type == "document"
                and not error.blocked_by_policy
                for error in test.network_errors
            ), "Expected actual HTTP 404 network evidence"

    expected_failures = (
        set(EXPECTED_FAILURES)
        if version == "buggy"
        else set()
    )

    assert actual_failures == expected_failures

    assert result.summary.failed == len(
        expected_failures
    )

    assert result.summary.passed == (
        8 - len(expected_failures)
    )

    print("\nSummary:", result.summary.model_dump())

    print("Execution ID:", result.execution_id)

    print("Total duration:", result.duration_ms, "ms")

    print("PASS: Expected regression baseline verified")

    return result


async def main():

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(
            660.0,
            connect=5.0,
        )
    ) as client:

        response = await client.get(
            f"{API}/api/dev/demoshop-test-plan"
        )

        assert response.status_code == 200

        plan = TestPlan.model_validate(
            response.json()
        )

        print("Plan:", plan.name)

        print("Test cases:", len(plan.tests))

        buggy = await run_suite(
            client,
            plan,
            "buggy",
        )

        fixed = await run_suite(
            client,
            plan,
            "fixed",
        )

        assert buggy.execution_id != fixed.execution_id

        print("\n" + "=" * 65)

        print("REGRESSION COMPARISON")

        print(
            "Buggy:",
            buggy.summary.passed,
            "passed,",
            buggy.summary.failed,
            "failed",
        )

        print(
            "Fixed:",
            fixed.summary.passed,
            "passed,",
            fixed.summary.failed,
            "failed",
        )

        print("SUCCESS: All four controlled defects detected")

        print("SUCCESS: All eight fixed-version tests passed")

        print("SUCCESS: Complete DemoShop regression suite verified")


if __name__ == "__main__":
    asyncio.run(main())
