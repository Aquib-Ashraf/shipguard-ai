import asyncio

from pydantic import TypeAdapter

from app.schemas.test_plan import TestStep

from app.schemas.test_execution import (
    ExecutionStatus,
)

from app.services.testing.browser_session import (
    suite_browser,
    test_browser_session,
)

from app.services.testing.actions import (
    execute_step,
)


ADAPTER = TypeAdapter(TestStep)

ORIGIN = "http://127.0.0.1:5173"


def selector(value):

    return {
        "strategy": "testid",
        "value": value,
    }


STEPS = [
    {
        "step_id": "navigate-home",
        "description": "Open the storefront",
        "action": "navigate",
        "path": ".",
    },
    {
        "step_id": "homepage-status",
        "description": "Verify homepage HTTP status",
        "action": "assert_http_status",
        "expected": 200,
    },
    {
        "step_id": "homepage-url",
        "description": "Verify homepage URL",
        "action": "assert_url",
        "expected": ".",
    },
    {
        "step_id": "login-visible",
        "description": "Verify login button visibility",
        "action": "assert_visible",
        "selector": selector("login-button"),
    },
    {
        "step_id": "logout-hidden",
        "description": "Verify initial logged-out state",
        "action": "assert_hidden",
        "selector": selector("logout-button"),
    },
    {
        "step_id": "search-fill",
        "description": "Search for Headphones",
        "action": "fill",
        "selector": selector("search-input"),
        "value": "Headphones",
    },
    {
        "step_id": "search-value",
        "description": "Verify search input value",
        "action": "assert_value",
        "selector": selector("search-input"),
        "expected": "Headphones",
    },
    {
        "step_id": "search-count",
        "description": "Verify matching product count",
        "action": "assert_count",
        "selector": selector("product-card"),
        "expected": 1,
    },
    {
        "step_id": "add-headphones",
        "description": "Add Headphones to the cart",
        "action": "click",
        "selector": selector("add-headphones"),
    },
    {
        "step_id": "cart-count",
        "description": "Verify cart item count",
        "action": "assert_text",
        "selector": selector("cart-count"),
        "expected": "1",
    },
    {
        "step_id": "increase-quantity",
        "description": "Increase Headphones quantity",
        "action": "click",
        "selector": {
            "strategy": "testid",
            "value": "increase-quantity",
            "scope": {
                "strategy": "testid",
                "value": "cart-item",
            },
        },
    },
    {
        "step_id": "cart-total",
        "description": "Verify total for two Headphones",
        "action": "assert_text",
        "selector": selector("cart-total"),
        "expected": "₹1000",
    },
    {
        "step_id": "about-click",
        "description": "Open the About page",
        "action": "click",
        "selector": selector("about-link"),
    },
    {
        "step_id": "about-status",
        "description": "Verify About HTTP status",
        "action": "assert_http_status",
        "expected": 200,
    },
]


async def verify_version(
    browser,
    version,
):

    target = f"{ORIGIN}/demo/{version}"

    failures = []

    print(f"\nVerifying {version}")

    async with test_browser_session(
        browser,
        target,
    ) as session:

        for payload in STEPS:

            step = ADAPTER.validate_python(
                payload
            )

            result = await execute_step(
                session,
                step,
            )

            print(
                f"{result.status.value}: "
                f"{result.step_id} "
                f"({result.duration_ms} ms)"
            )

            if result.status != ExecutionStatus.PASSED:

                print(
                    "  Expected:",
                    result.expected,
                )

                print(
                    "  Actual:",
                    result.actual,
                )

                print(
                    "  Reason:",
                    result.error.code,
                )

                if result.status != ExecutionStatus.FAILED:
                    raise AssertionError(
                        result.model_dump_json(
                            indent=2
                        )
                    )

                failures.append(
                    result.step_id
                )

    expected_failures = (
        [
            "search-count",
            "cart-total",
            "about-status",
        ]
        if version == "buggy"
        else []
    )

    assert failures == expected_failures, (
        failures,
        expected_failures,
    )

    assert len(browser.contexts) == 0

    print(
        f"PASS: {version} produced "
        "the expected observed outcomes"
    )


async def main():

    async with suite_browser() as browser:

        await verify_version(
            browser,
            "buggy",
        )

        await verify_version(
            browser,
            "fixed",
        )

    print(
        "\nSUCCESS: Actual browser actions verified"
    )


if __name__ == "__main__":
    asyncio.run(main())
