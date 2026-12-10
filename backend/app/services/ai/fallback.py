"""Deterministic fallback for authorized website testing."""

from app.schemas.test_plan import TestPlan

from app.devtools.demoshop_suite import (
    build_demoshop_plan,
)

from app.services.testing.judgedesk_suite import (
    build_judgedesk_plan,
)

from app.services.targets.registry import (
    JUDGEDESK_URL,
    get_target_profile,
)

from app.services.testing.navigation import (
    validate_test_target,
)

from app.services.ai.planner import (
    validate_plan_navigation,
)


FALLBACK_ERROR_CODES = frozenset({
    "gemini_unavailable",
    "gemini_rate_limited",
    "gemini_timeout",
})


def build_fallback_plan(target_url: str) -> TestPlan:
    """Return a predefined, validated test plan."""

    target_url = validate_test_target(target_url)

    profile = get_target_profile(target_url)

    if profile is None:
        raise ValueError("Unsupported fallback target")

    if target_url == JUDGEDESK_URL:
        plan = build_judgedesk_plan()

    elif not profile.external and target_url.endswith(
        ("/demo/buggy", "/demo/fixed")
    ):
        plan = build_demoshop_plan()

    else:
        raise ValueError("Unsupported fallback target")

    validate_plan_navigation(plan, target_url)

    return plan
