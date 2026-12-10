import unittest

from unittest.mock import patch

from app.services.ai.fallback import (
    build_fallback_plan,
    FALLBACK_ERROR_CODES,
)

from app.services.targets.registry import JUDGEDESK_URL
from app.services.testing.errors import InvalidTestError


BUGGY = "http://127.0.0.1:5173/demo/buggy"
FIXED = "http://127.0.0.1:5173/demo/fixed"


class FallbackPlannerTests(unittest.TestCase):

    def test_buggy_suite(self):
        self.assertEqual(
            len(build_fallback_plan(BUGGY).tests),
            8,
        )

    def test_fixed_suite(self):
        self.assertEqual(
            len(build_fallback_plan(FIXED).tests),
            8,
        )

    def test_version_independent(self):
        self.assertEqual(
            build_fallback_plan(BUGGY),
            build_fallback_plan(FIXED),
        )

    @patch.dict(
        "os.environ",
        {"ENABLE_EXTERNAL_TARGETS": "true"},
    )
    def test_judgedesk_suite(self):
        self.assertEqual(
            len(build_fallback_plan(JUDGEDESK_URL).tests),
            10,
        )

    @patch.dict(
        "os.environ",
        {"ENABLE_EXTERNAL_TARGETS": "false"},
    )
    def test_disabled_external_target(self):
        with self.assertRaises(InvalidTestError):
            build_fallback_plan(JUDGEDESK_URL)

    def test_unauthorized_target(self):
        with self.assertRaises(InvalidTestError):
            build_fallback_plan("https://example.com/")

    def test_independent_plans(self):
        first = build_fallback_plan(BUGGY)
        first.tests.clear()

        self.assertEqual(
            len(build_fallback_plan(BUGGY).tests),
            8,
        )

    def test_approved_errors(self):
        self.assertEqual(
            FALLBACK_ERROR_CODES,
            {
                "gemini_unavailable",
                "gemini_rate_limited",
                "gemini_timeout",
            },
        )
