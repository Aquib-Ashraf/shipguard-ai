import asyncio
import json
import sys

from pathlib import Path

from app.schemas.test_plan import TestPlan

from app.services.discovery.service import (
    discover_website,
)

from app.services.ai.planner import (
    ai_planner,
)

from app.services.ai.errors import (
    AIPlanningError,
)


TARGET_URL = (
    "http://127.0.0.1:5173/demo/buggy"
)


EXPECTED_FUNCTIONALITY = """
DemoShop is an online storefront.

Customers should be able to browse products,
search for products, sign in using valid
credentials, manage their shopping cart,
and navigate to informational pages.

Functional requirements:

1. The storefront should load successfully
   and display available products.

2. Login requires a valid email address
   and password. Empty credentials and
   incorrect credentials must be rejected.

3. The valid demonstration credentials are
   demo@example.com and Demo123!.

4. Product search should return only
   products matching the search query.
   Searching for a nonexistent product
   should show an empty-results state.

5. Customers should be able to add products
   to the cart, increase or decrease quantities,
   and remove products.

6. The cart item count should reflect
   the total quantity of products.

7. The cart total should equal the sum of
   each product's price multiplied by
   its quantity.

8. The About navigation link should open
   a successfully loaded informational page.

Generate independent, non-destructive tests
using the discovered website structure.
Prefer target-independent navigation so that
the same plan can be reused against another
version of the storefront.
""".strip()


async def verify():

    print("=" * 70)
    print("SHIPGUARD AI - LIVE AI PLANNER VERIFICATION")
    print("=" * 70)

    print("\nTarget:", TARGET_URL)

    print("\n[1] Running website discovery...")

    discovery = await discover_website(
        TARGET_URL
    )

    if discovery.status != "success":

        print("FAIL: Website discovery failed")

        if discovery.error:
            print(
                "Error:",
                discovery.error.message,
            )

        return 1

    print("PASS: Website discovery completed")
    print("Page title:", discovery.page_title)
    print("HTTP status:", discovery.http_status)
    print("Discovered elements:", len(discovery.elements))
    print("Discovered links:", len(discovery.links))
    print("Discovery duration:", discovery.duration_ms, "ms")

    print("\n[2] Requesting Gemini test plan...")

    try:

        result = await ai_planner.generate_plan(
            target_url=TARGET_URL,
            discovery=discovery,
            expected_functionality=(
                EXPECTED_FUNCTIONALITY
            ),
        )

    except AIPlanningError as exc:

        print("FAIL: AI planning failed")
        print("Error code:", exc.code)
        print("Message:", exc.message)

        return 1

    print("PASS: Gemini returned a validated plan")

    print("\n[3] Planning metadata")

    print("Model:", result.model)
    print("Attempts:", result.attempts)
    print("Planning duration:", result.duration_ms, "ms")
    print("Generated tests:", result.generated_test_count)

    print("\nToken usage:")
    print("Input:", result.token_usage.input_tokens)
    print("Output:", result.token_usage.output_tokens)
    print("Thinking:", result.token_usage.thinking_tokens)
    print("Total:", result.token_usage.total_tokens)

    plan = result.plan

    print("\n[4] Generated test cases")

    for index, test in enumerate(
        plan.tests,
        start=1,
    ):

        print("\n" + "-" * 70)

        print(f"Test {index}: {test.name}")
        print("Test ID:", test.test_id)
        print("Objective:", test.description)
        print("Expected:", test.expected_behavior)
        print("Steps:", len(test.steps))

        for step_index, step in enumerate(
            test.steps,
            start=1,
        ):

            print(
                f"  {step_index}. "
                f"{step.action}: "
                f"{step.description}"
            )

    print("\n[5] Verifying reusable execution schema")

    serialized_plan = plan.model_dump_json(
        indent=2
    )

    restored_plan = TestPlan.model_validate_json(
        serialized_plan
    )

    assert (
        restored_plan.model_dump()
        == plan.model_dump()
    )

    print("PASS: Plan serialization and validation")

    print("\n[6] Saving the generated plan")

    output_directory = Path(
        "artifacts/ai-plans"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        output_directory
        / "latest-generated-plan.json"
    )

    output_path.write_text(
        serialized_plan,
        encoding="utf-8",
    )

    print("Saved:", output_path.resolve())

    print("\n" + "=" * 70)
    print("SUCCESS: LIVE AI PLANNER VERIFIED")
    print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(verify()))