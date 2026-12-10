import asyncio

from pathlib import Path

from app.services.targets.registry import JUDGEDESK_URL
from app.services.discovery.service import discover_website
from app.services.ai.planner import AIPlanner
from app.services.testing.executor import execute_test_suite


REQUIREMENTS = """
Test the JudgeDesk homepage and room-entry form.

Functional requirements:
- The homepage must load with HTTP status 200.
- Room Id and Your Name inputs must be editable.
- Join Room must be disabled when either field is empty.
- Create ID must generate a nonempty room ID.
- Both populated fields must enable Join Room.
- Clearing either field must disable Join Room.
- Entered input values must be retained.

Authorized testing scope:
- Never click Join Room.
- Never join or create a live collaboration session.
- The only permitted button click is Create ID.
- Use only these synthetic input values:
  shipguard-test-room
  ShipGuard Tester
  An empty string for clearing inputs.

Selector requirements:
- Room Id: CSS input[placeholder="Room Id"]
- Your Name: CSS input[placeholder="Your Name"]
- Create ID: role button, name Create ID, exact true.
- Join Room: role button, name Join Room, exact true.
- Use plain CSS selectors, not escaped CSS selectors.

Use assert_enabled, assert_disabled, assert_editable,
assert_not_empty and assert_value where appropriate.

Use "." for homepage navigation.
Generate independent functional tests with meaningful
outcome assertions after relevant actions.
"""


async def main():

    desktop = Path.home() / "Desktop"

    print("===== STAGE 1: WEBSITE DISCOVERY =====")

    discovery = await discover_website(JUDGEDESK_URL)

    print("Discovery status:", discovery.status)
    print("Page title:", discovery.page_title)
    print("Elements:", len(discovery.elements))

    if discovery.status != "success":
        print("Discovery error:", discovery.error)
        return

    print("\n===== STAGE 2: GEMINI TEST PLANNING =====")

    planner = AIPlanner()

    planning = await planner.generate_plan(
        target_url=JUDGEDESK_URL,
        discovery=discovery,
        expected_functionality=REQUIREMENTS,
    )

    print("AI model:", planning.model)
    print("Attempts:", planning.attempts)
    print("Generated tests:", planning.generated_test_count)
    print("Planning duration:", planning.duration_ms, "ms")

    plan_path = desktop / "shipguard-judgedesk-ai-plan.json"

    plan_path.write_text(
        planning.plan.model_dump_json(indent=2)
    )

    print("\n===== AI-GENERATED TEST PLAN =====")

    for test in planning.plan.tests:
        print("\nTEST:", test.name)
        print("Expected:", test.expected_behavior)

        for step in test.steps:
            print(" -", step.action, "|", step.description)

    print("\n===== STAGE 3: TEST EXECUTION =====")

    result = await execute_test_suite(
        target_url=JUDGEDESK_URL,
        plan=planning.plan,
    )

    print(result.summary.model_dump_json(indent=2))

    print("\n===== TEST RESULTS =====")

    for test in result.results:

        print(test.status.value, "|", test.name)

        if test.failure:
            print("  Reason:", test.failure.reason)
            print("  Expected:", test.failure.expected)
            print("  Actual:", test.failure.actual)

    report_path = (
        desktop / "shipguard-judgedesk-ai-execution.json"
    )

    report_path.write_text(
        result.model_dump_json(indent=2)
    )

    print("\nPlan saved:", plan_path)
    print("Report saved:", report_path)
    print("Execution duration:", result.duration_ms, "ms")


if __name__ == "__main__":
    asyncio.run(main())
