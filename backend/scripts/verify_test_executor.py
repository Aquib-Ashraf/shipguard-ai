import asyncio

from pathlib import Path

from app.core.browser_config import SCREENSHOT_DIR

from app.schemas.test_plan import TestPlan

from app.schemas.test_execution import (
    ExecutionStatus,
)

from app.services.testing.executor import (
    execute_test_suite,
)


ORIGIN = "http://127.0.0.1:5173"


def selector(value):

    return {
        "strategy": "testid",
        "value": value,
    }


PLAN = TestPlan.model_validate({
    "plan_id": "executor-integration",
    "name": "Executor integration verification",
    "description": "Verify actual browser suite execution",
    "tests": [
        {
            "test_id": "homepage",
            "name": "Homepage loads",
            "description": "Verify storefront response",
            "expected_behavior": "Homepage returns HTTP 200",
            "steps": [
                {
                    "step_id": "http-status",
                    "description": "Verify HTTP response",
                    "action": "assert_http_status",
                    "expected": 200,
                },
                {
                    "step_id": "add-product",
                    "description": "Add a product to the cart",
                    "action": "click",
                    "selector": selector(
                        "add-headphones"
                    ),
                },
                {
                    "step_id": "cart-count",
                    "description": "Verify cart count",
                    "action": "assert_text",
                    "selector": selector(
                        "cart-count"
                    ),
                    "expected": "1",
                },
            ],
        },
        {
            "test_id": "search",
            "name": "Search returns matching products",
            "description": "Search for Headphones",
            "expected_behavior": "Exactly one product matches",
            "steps": [
                {
                    "step_id": "search-input",
                    "description": "Enter search query",
                    "action": "fill",
                    "selector": selector(
                        "search-input"
                    ),
                    "value": "Headphones",
                },
                {
                    "step_id": "search-count",
                    "description": "Verify result count",
                    "action": "assert_count",
                    "selector": selector(
                        "product-card"
                    ),
                    "expected": 1,
                },
                {
                    "step_id": "matching-product",
                    "description": "Verify matching product",
                    "action": "assert_visible",
                    "selector": selector(
                        "add-headphones"
                    ),
                },
            ],
        },
        {
            "test_id": "isolation",
            "name": "Fresh cart is empty",
            "description": "Verify independent browser state",
            "expected_behavior": "Cart starts with zero items",
            "steps": [
                {
                    "step_id": "empty-cart",
                    "description": "Verify empty cart",
                    "action": "assert_text",
                    "selector": selector(
                        "cart-count"
                    ),
                    "expected": "0",
                },
            ],
        },
        {
            "test_id": "about",
            "name": "About page loads",
            "description": "Verify About navigation",
            "expected_behavior": "About returns HTTP 200",
            "steps": [
                {
                    "step_id": "about-click",
                    "description": "Click About link",
                    "action": "click",
                    "selector": selector(
                        "about-link"
                    ),
                },
                {
                    "step_id": "about-status",
                    "description": "Verify About HTTP response",
                    "action": "assert_http_status",
                    "expected": 200,
                },
            ],
        },
    ],
})


def verify_screenshot(url):

    assert url is not None

    filename = Path(url).name

    path = SCREENSHOT_DIR / filename

    assert path.is_file()

    with path.open("rb") as file:

        assert file.read(8) == (
            b"\x89PNG\r\n\x1a\n"
        )

    print("  Screenshot verified:", url)


async def verify_version(version):

    target = f"{ORIGIN}/demo/{version}"

    print(f"\nExecuting suite against {version}")

    result = await execute_test_suite(
        target,
        PLAN,
    )

    assert result.error is None

    for test in result.results:

        print(
            f"{test.status.value}: "
            f"{test.name} "
            f"({test.duration_ms} ms)"
        )

        if test.failure:

            print(
                "  Failed step:",
                test.failure.failed_step_id,
            )

            print(
                "  Expected:",
                test.failure.expected,
            )

            print(
                "  Actual:",
                test.failure.actual,
            )

            print(
                "  Reason:",
                test.failure.reason.code,
            )

            verify_screenshot(
                test.failure.screenshot_url
            )

    print(
        "Summary:",
        result.summary.model_dump(),
    )

    print(
        "Duration:",
        result.duration_ms,
        "ms",
    )

    assert result.summary.total == 4

    assert result.summary.errors == 0
    assert result.summary.invalid == 0
    assert result.summary.inconclusive == 0
    assert result.summary.skipped == 0

    expected_failures = (
        {"search", "about"}
        if version == "buggy"
        else set()
    )

    actual_failures = {
        test.test_id
        for test in result.results
        if test.status == ExecutionStatus.FAILED
    }

    assert actual_failures == expected_failures

    if version == "buggy":

        search = next(
            test
            for test in result.results
            if test.test_id == "search"
        )

        assert search.failure.expected == 1
        assert search.failure.actual == 4

        assert (
            search.steps[-1].status
            == ExecutionStatus.SKIPPED
        )

        about = next(
            test
            for test in result.results
            if test.test_id == "about"
        )

        assert about.failure.expected == 200
        assert about.failure.actual == 404

    print("PASS: Expected execution outcomes verified")

    return result


async def main():

    buggy = await verify_version("buggy")
    fixed = await verify_version("fixed")

    repeated = await verify_version("fixed")

    assert (
        repeated.execution_id
        != fixed.execution_id
    )

    assert repeated.summary == fixed.summary

    assert buggy.summary.failed == 2
    assert fixed.summary.passed == 4

    print("\nPASS: Repeated execution verified")

    print(
        "SUCCESS: Deterministic test executor verified"
    )


if __name__ == "__main__":
    asyncio.run(main())
