import asyncio
import json

from pathlib import Path

from app.schemas.test_plan import TestPlan
from app.services.testing.executor import execute_test_suite
from app.services.targets.registry import JUDGEDESK_URL


from app.services.testing.judgedesk_suite import (
    build_judgedesk_plan,
)

plan = build_judgedesk_plan()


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
