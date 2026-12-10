import asyncio
import json

from pathlib import Path

from app.schemas.test_plan import TestPlan
from app.services.testing.executor import execute_test_suite
from app.services.targets.registry import JUDGEDESK_URL


ROOM = {
    "strategy": "css",
    "value": 'input[placeholder="Room Id"]',
}

NAME = {
    "strategy": "css",
    "value": 'input[placeholder="Your Name"]',
}

CREATE = {
    "strategy": "role",
    "value": "button",
    "name": "Create ID",
    "exact": True,
}

JOIN = {
    "strategy": "role",
    "value": "button",
    "name": "Join Room",
    "exact": True,
}


def step(action, selector=None, **fields):
    result = {
        "action": action,
        "description": action.replace("_", " "),
        **fields,
    }

    if selector is not None:
        result["selector"] = selector

    return result


def build_test_case(test_id, name, steps):
    return {
        "test_id": test_id,
        "name": name,
        "description": name,
        "expected_behavior": "[REQUIREMENT] " + name,
        "steps": [
            {
                "step_id": f"step-{i + 1}",
                **item,
            }
            for i, item in enumerate(steps)
        ],
    }


plan = TestPlan.model_validate({
    "plan_id": "judgedesk-functional-v1",
    "name": "JudgeDesk functional test suite",
    "description": "Authorized homepage and room-entry testing",
    "tests": [
        build_test_case(
            "homepage",
            "Homepage loads successfully",
            [
                step("navigate", path="."),
                step("assert_http_status", expected=200),
                step("assert_visible", ROOM),
                step("assert_visible", NAME),
            ],
        ),
        build_test_case(
            "editable-fields",
            "Both input fields are editable",
            [
                step("assert_editable", ROOM),
                step("assert_editable", NAME),
            ],
        ),
        build_test_case(
            "empty-form",
            "Join Room is disabled for an empty form",
            [
                step("assert_disabled", JOIN),
            ],
        ),
        build_test_case(
            "room-only",
            "Room ID alone cannot enable Join Room",
            [
                step(
                    "fill", ROOM,
                    value="shipguard-test-room",
                ),
                step("assert_disabled", JOIN),
            ],
        ),
        build_test_case(
            "name-only",
            "Name alone cannot enable Join Room",
            [
                step(
                    "fill", NAME,
                    value="ShipGuard Tester",
                ),
                step("assert_disabled", JOIN),
            ],
        ),
        build_test_case(
            "generate-room",
            "Create ID generates a nonempty room ID",
            [
                step("assert_value", ROOM, expected=""),
                step("click", CREATE),
                step("assert_not_empty", ROOM),
            ],
        ),
        build_test_case(
            "complete-form",
            "Both required fields enable Join Room",
            [
                step(
                    "fill", ROOM,
                    value="shipguard-test-room",
                ),
                step(
                    "fill", NAME,
                    value="ShipGuard Tester",
                ),
                step("assert_enabled", JOIN),
            ],
        ),
        build_test_case(
            "clear-name",
            "Clearing the name disables Join Room",
            [
                step(
                    "fill", ROOM,
                    value="shipguard-test-room",
                ),
                step(
                    "fill", NAME,
                    value="ShipGuard Tester",
                ),
                step("assert_enabled", JOIN),
                step("fill", NAME, value=""),
                step("assert_disabled", JOIN),
            ],
        ),
        build_test_case(
            "clear-room",
            "Clearing the room ID disables Join Room",
            [
                step(
                    "fill", ROOM,
                    value="shipguard-test-room",
                ),
                step(
                    "fill", NAME,
                    value="ShipGuard Tester",
                ),
                step("assert_enabled", JOIN),
                step("fill", ROOM, value=""),
                step("assert_disabled", JOIN),
            ],
        ),
        build_test_case(
            "input-values",
            "Input fields retain entered values",
            [
                step(
                    "fill", ROOM,
                    value="shipguard-test-room",
                ),
                step(
                    "assert_value", ROOM,
                    expected="shipguard-test-room",
                ),
                step(
                    "fill", NAME,
                    value="ShipGuard Tester",
                ),
                step(
                    "assert_value", NAME,
                    expected="ShipGuard Tester",
                ),
            ],
        ),
    ],
})


async def main():
    print("Target:", JUDGEDESK_URL)
    print("Total tests:", len(plan.tests))
    print("Starting deterministic execution...\n")

    result = await execute_test_suite(
        target_url=JUDGEDESK_URL,
        plan=plan,
    )

    print("\n===== EXECUTION SUMMARY =====")
    print(result.summary.model_dump_json(indent=2))

    print("\n===== INDIVIDUAL RESULTS =====")

    for test_result in result.results:
        print(
            test_result.status.value,
            "|",
            test_result.name,
        )

        if test_result.failure:
            print("  Reason:", test_result.failure.reason)
            print("  Step:", test_result.failure.failed_step_id)
            print("  Expected:", test_result.failure.expected)
            print("  Actual:", test_result.failure.actual)

    output = (
        Path.home()
        / "Desktop"
        / "shipguard-judgedesk-execution.json"
    )

    output.write_text(
        result.model_dump_json(indent=2)
    )

    print("\nDuration:", result.duration_ms, "ms")
    print("Report saved:", output)


if __name__ == "__main__":
    asyncio.run(main())
