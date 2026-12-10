from app.core.public_scan_policy import (
    get_public_requirements,
    DEMO_REQUIREMENTS,
    JUDGEDESK_REQUIREMENTS,
)


def test_buggy_demo_requirements():
    assert get_public_requirements(
        "http://127.0.0.1:8000/demo/buggy"
    ) == DEMO_REQUIREMENTS


def test_fixed_demo_requirements():
    assert get_public_requirements(
        "http://127.0.0.1:8000/demo/fixed"
    ) == DEMO_REQUIREMENTS


def test_judgedesk_requirements():
    assert get_public_requirements(
        "https://judgedesk.onrender.com/"
    ) == JUDGEDESK_REQUIREMENTS


def test_judgedesk_scope_restrictions():
    assert "Do not click Join Room" in JUDGEDESK_REQUIREMENTS
    assert "synthetic" in JUDGEDESK_REQUIREMENTS


import pytest
from types import SimpleNamespace

from app.core.config import settings
from app.schemas.scan import ScanRequest
from app.services.scan import orchestrator


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "environment,url,expected",
    [
        (
            "production",
            "https://judgedesk.onrender.com/",
            JUDGEDESK_REQUIREMENTS,
        ),
        (
            "production",
            "http://127.0.0.1:8000/demo/buggy",
            DEMO_REQUIREMENTS,
        ),
        (
            "production",
            "http://127.0.0.1:8000/demo/fixed",
            DEMO_REQUIREMENTS,
        ),
        (
            "development",
            "https://judgedesk.onrender.com/",
            "Custom test instructions",
        ),
    ],
)
async def test_scan_policy_enforcement(
    monkeypatch, environment, url, expected
):
    monkeypatch.setattr(
        settings, "environment", environment
    )

    captured = []

    async def fake_core_scan(request, **kwargs):
        captured.append(request.requirements)
        return SimpleNamespace(execution=None)

    monkeypatch.setattr(
        orchestrator,
        "run_core_scan",
        fake_core_scan,
    )

    request = ScanRequest(
        url=url,
        requirements="Custom test instructions",
    )

    await orchestrator.run_scan(request)

    assert captured == [expected]
    assert request.requirements == "Custom test instructions"
