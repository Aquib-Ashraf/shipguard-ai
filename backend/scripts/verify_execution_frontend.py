import asyncio

from playwright.async_api import async_playwright, expect


FRONTEND_URL = "http://127.0.0.1:5173"
EXECUTION_TIMEOUT = 360_000

EXPECTED_FAILED_TESTS = {
    "TC-004",
    "TC-005",
    "TC-007",
    "TC-008",
}


async def run_suite(page, version):
    await page.get_by_test_id(
        f"execution-select-{version}"
    ).click()

    run_button = page.get_by_test_id("run-test-suite")

    await expect(run_button).to_be_enabled()

    async with page.expect_response(
        lambda response: (
            response.url.endswith("/api/execute-tests")
            and response.request.method == "POST"
        ),
        timeout=EXECUTION_TIMEOUT,
    ) as response_info:
        await run_button.click()

    response = await response_info.value

    assert response.status == 200, (
        f"Execution API returned HTTP {response.status}"
    )

    payload = await response.json()

    await expect(run_button).to_be_enabled(
        timeout=EXECUTION_TIMEOUT
    )

    await expect(
        page.get_by_test_id("execution-results")
    ).to_be_visible()

    return payload


async def verify_summary(page, payload, passed, failed):
    summary = payload["summary"]

    assert summary["total"] == 8
    assert summary["passed"] == passed
    assert summary["failed"] == failed

    for key in ("invalid", "errors", "inconclusive", "skipped"):
        assert summary[key] == 0, (
            f"Unexpected {key}: {summary[key]}"
        )

    pass_rate = round(passed / 8 * 100)

    await expect(
        page.get_by_test_id("execution-passed")
    ).to_contain_text(str(passed))

    await expect(
        page.get_by_test_id("execution-failed")
    ).to_contain_text(str(failed))

    await expect(
        page.get_by_test_id("execution-pass-rate")
    ).to_contain_text(f"{pass_rate}%")

    await expect(
        page.get_by_test_id("test-result-card")
    ).to_have_count(8)


async def verify_failure_evidence(page, payload):
    failed_results = {
        result["test_id"]: result
        for result in payload["results"]
        if result["status"] == "FAILED"
    }

    assert set(failed_results) == EXPECTED_FAILED_TESTS

    for test_id in sorted(EXPECTED_FAILED_TESTS):
        result = failed_results[test_id]
        failure = result["failure"]

        assert failure is not None
        assert failure["screenshot_url"]
        assert failure["reason"]["code"] == "assertion_failed"

        card = page.locator(
            f'[data-testid="test-result-card"]'
            f'[data-test-id="{test_id}"]'
        )

        await expect(card).to_be_visible()

        evidence = card.get_by_test_id("failure-evidence")

        if not await evidence.is_visible():
            summary = card.locator("summary")

            if await summary.count() == 1:
                await summary.click()
            else:
                await card.click()

        await expect(evidence).to_be_visible()

        screenshot = card.get_by_test_id("failure-screenshot")

        await expect(screenshot).to_be_visible()

        await screenshot.scroll_into_view_if_needed()

        await expect(screenshot).to_have_js_property(
            "complete",
            True,
            timeout=15_000,
        )

        image_width = await screenshot.evaluate(
            "(image) => image.naturalWidth"
        )

        assert image_width > 0, (
            f"Screenshot failed to load for {test_id}"
        )

        print(f"PASS: {test_id} failure evidence")

    cart_failure = failed_results["TC-007"]["failure"]

    assert cart_failure["expected"] == "₹1000"
    assert cart_failure["actual"] == "₹500"

    print("PASS: Cart expected and actual values")

    about_failure = failed_results["TC-008"]["failure"]

    assert about_failure["expected"] == 200
    assert about_failure["actual"] == 404

    print("PASS: Actual About page HTTP 404 detected")


async def verify_filtering(page):
    filter_control = page.get_by_test_id("execution-filter")

    await filter_control.select_option("FAILED")

    await expect(
        page.get_by_test_id("test-result-card")
    ).to_have_count(4)

    await filter_control.select_option("PASSED")

    await expect(
        page.get_by_test_id("test-result-card")
    ).to_have_count(4)

    await filter_control.select_option("ALL")

    await expect(
        page.get_by_test_id("test-result-card")
    ).to_have_count(8)

    print("PASS: Result filtering")


async def main():
    javascript_errors = []

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True
        )

        try:
            context = await browser.new_context(
                viewport={"width": 1440, "height": 1000}
            )

            try:
                page = await context.new_page()

                page.on(
                    "pageerror",
                    lambda error: javascript_errors.append(
                        str(error)
                    ),
                )

                await page.goto(
                    FRONTEND_URL,
                    wait_until="domcontentloaded",
                )

                diagnostics = page.get_by_test_id(
                    "test-execution-diagnostics"
                )

                await expect(diagnostics).to_be_visible()

                print("PASS: Execution diagnostics visible")

                print("\nRunning Buggy DemoShop...")

                buggy_payload = await run_suite(page, "buggy")

                await verify_summary(
                    page,
                    buggy_payload,
                    passed=4,
                    failed=4,
                )

                print("PASS: Buggy summary 4 passed, 4 failed")

                await verify_failure_evidence(
                    page,
                    buggy_payload,
                )

                await verify_filtering(page)

                print("\nRunning Fixed DemoShop...")

                fixed_payload = await run_suite(page, "fixed")

                await verify_summary(
                    page,
                    fixed_payload,
                    passed=8,
                    failed=0,
                )

                assert all(
                    result["status"] == "PASSED"
                    for result in fixed_payload["results"]
                )

                await expect(
                    page.locator(
                        '[data-testid="test-result-card"]'
                        '[data-status="FAILED"]'
                    )
                ).to_have_count(0)

                print("PASS: Fixed summary 8 passed, 0 failed")

                assert not javascript_errors, (
                    f"Frontend JavaScript errors: "
                    f"{javascript_errors}"
                )

                print("PASS: No frontend JavaScript errors")

            finally:
                await context.close()

        finally:
            await browser.close()

    print(
        "\nSUCCESS: Frontend execution diagnostics verified"
    )


if __name__ == "__main__":
    asyncio.run(main())
