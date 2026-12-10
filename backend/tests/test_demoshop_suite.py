import unittest

import httpx

from app.main import app

from app.devtools.demoshop_suite import (
    build_demoshop_plan,
)

from app.schemas.test_plan import (
    TestPlan,
    ASSERTION_ACTIONS,
)


class DemoShopSuiteTests(unittest.TestCase):

    def test_plan_is_valid(self):

        plan = build_demoshop_plan()

        self.assertIsInstance(plan, TestPlan)

    def test_eight_cases(self):

        plan = build_demoshop_plan()

        self.assertEqual(len(plan.tests), 8)

    def test_total_steps(self):

        plan = build_demoshop_plan()

        self.assertEqual(
            sum(len(test.steps) for test in plan.tests),
            29,
        )

    def test_unique_test_ids(self):

        plan = build_demoshop_plan()

        ids = [test.test_id for test in plan.tests]

        self.assertEqual(
            len(ids),
            len(set(ids)),
        )

    def test_every_case_has_assertion(self):

        plan = build_demoshop_plan()

        for test in plan.tests:

            self.assertTrue(
                any(
                    step.action in ASSERTION_ACTIONS
                    for step in test.steps
                )
            )

    def test_version_independent_plan(self):

        plan = build_demoshop_plan()

        serialized = plan.model_dump_json()

        self.assertNotIn("/demo/buggy", serialized)

        self.assertNotIn("/demo/fixed", serialized)

    def test_no_shared_mutable_plan(self):

        first = build_demoshop_plan()

        first.tests.clear()

        second = build_demoshop_plan()

        self.assertEqual(len(second.tests), 8)

    def test_expected_test_ids(self):

        plan = build_demoshop_plan()

        self.assertEqual(
            [test.test_id for test in plan.tests],
            [
                f"TC-{index:03d}"
                for index in range(1, 9)
            ],
        )


class DemoShopPlanAPITests(
    unittest.IsolatedAsyncioTestCase
):

    async def test_plan_endpoint(self):

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:

            response = await client.get(
                "/api/dev/demoshop-test-plan"
            )

        self.assertEqual(response.status_code, 200)

        plan = TestPlan.model_validate(
            response.json()
        )

        self.assertEqual(len(plan.tests), 8)

    async def test_endpoint_no_cache(self):

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:

            response = await client.get(
                "/api/dev/demoshop-test-plan"
            )

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )


if __name__ == "__main__":
    unittest.main()
