import asyncio
import json

from unittest.mock import AsyncMock, patch

from app.core.config import settings
from app.schemas.scan import ScanRequest
from app.services.ai.errors import GeminiUnavailableError
from app.services.scan.orchestrator import run_scan
from app.services.targets.registry import JUDGEDESK_URL


async def main():

    assert settings.environment == "production"

    targets = [
        "http://127.0.0.1:8000/demo/buggy",
        "http://127.0.0.1:8000/demo/fixed",
        JUDGEDESK_URL,
    ]

    for target in targets:

        print("\n" + "=" * 60)
        print("TARGET:", target)

        with patch(
            "app.services.scan.orchestrator.ai_planner.generate_plan",
            new_callable=AsyncMock,
        ) as planner:

            planner.side_effect = GeminiUnavailableError()

            report = await run_scan(
                ScanRequest(url=target)
            )

            planner.assert_awaited_once()

        print("Status:", report.status)
        print("Error:", report.error)
        print("Persisted:", report.persisted)
        print("Storage warning:", report.storage_warning)
        print("Scan ID:", report.scan_id)
        print("Plan hash:", report.plan_hash)

        assert report.planning is not None

        print("Planning source:", report.planning.source)
        print("Fallback reason:", report.planning.fallback_reason)

        assert (
            report.planning.source
            == "deterministic_fallback"
        )

        assert (
            report.planning.fallback_reason
            == "gemini_unavailable"
        )

        assert report.execution is not None

        print(
            json.dumps(
                report.execution.summary.model_dump(),
                indent=2,
            )
        )

        for result in report.execution.results:
            print(result.status.value, "|", result.name)

        assert report.status == "completed"
        assert report.persisted
        assert report.plan_hash

        if target.endswith("/demo/buggy"):
            assert report.execution.summary.failed == 4

        elif target.endswith("/demo/fixed"):
            assert report.execution.summary.passed == 8

        else:
            assert report.execution.summary.passed == 10
            assert report.discovery.screenshot_url is None

        print("PASS: Complete fallback pipeline")

    print("\nPASS: All three fallback targets verified")


if __name__ == "__main__":
    asyncio.run(main())
