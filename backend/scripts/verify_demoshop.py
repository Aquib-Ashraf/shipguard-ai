"""Deterministic verification of the controlled DemoShop environments.

This script is a development verification tool.
It must not be used as input to the AI test generation pipeline.
"""

import argparse
import asyncio
import re
import sys
import time

from playwright.async_api import async_playwright, expect


DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "Demo123!"

PRODUCTS = {
    "Headphones": 500,
    "Wireless Mouse": 800,
    "Keyboard": 1200,
    "Smartwatch": 1500,
}

EXPECTED = {
    "buggy": {
        "accepts_wrong_password": True,
        "headphones_search_count": 4,
        "two_headphones_total": 500,
        "mixed_cart_total": 1300,
        "about_status": 404,
    },
    "fixed": {
        "accepts_wrong_password": False,
        "headphones_search_count": 1,
        "two_headphones_total": 1000,
        "mixed_cart_total": 1800,
        "about_status": 200,
    },
}


def passed(message):
    print(f"  PASS: {message}", flush=True)


def currency_pattern(amount):
    formatted = f"{amount:,}"

    return re.compile(
        rf"^\s*₹\s*(?:{amount}|{formatted})\s*$"
    )


async def assert_total(page, amount):
    await expect(
        page.get_by_test_id("cart-total")
    ).to_have_text(currency_pattern(amount))


async def assert_cart_count(page, count):
    await expect(
        page.get_by_test_id("cart-count")
    ).to_have_text(str(count))

    await expect(
        page.get_by_test_id("nav-cart-count")
    ).to_have_text(str(count))


def cart_item(page, name):
    return page.get_by_test_id("cart-item").filter(
        has_text=name
    )


async def open_storefront(page, base_url, version):
    response = await page.goto(
        f"{base_url}/demo/{version}",
        wait_until="domcontentloaded",
    )

    assert response is not None
    assert response.status == 200, (
        f"Storefront returned HTTP {response.status}"
    )

    await expect(
        page.get_by_test_id("demo-shop")
    ).to_be_visible()

    await expect(
        page.get_by_test_id("product-card")
    ).to_have_count(4)


async def submit_login(page, email, password):
    await page.get_by_test_id(
        "email-input"
    ).fill(email)

    await page.get_by_test_id(
        "password-input"
    ).fill(password)

    await page.get_by_test_id(
        "login-button"
    ).click()


async def verify_initial_state(page):
    await expect(
        page.get_by_test_id("login-button")
    ).to_be_visible()

    await expect(
        page.get_by_test_id("logout-button")
    ).to_have_count(0)

    await expect(
        page.get_by_test_id("cart-item")
    ).to_have_count(0)

    await assert_cart_count(page, 0)
    await assert_total(page, 0)


async def verify_catalog(page):
    cards = page.get_by_test_id("product-card")

    await expect(cards).to_have_count(4)

    for name, price in PRODUCTS.items():
        card = cards.filter(has_text=name)

        await expect(card).to_have_count(1)
        await expect(card).to_be_visible()

        formatted = f"{price:,}"

        await expect(card).to_contain_text(
            re.compile(
                rf"₹\s*(?:{price}|{formatted})(?!\d)"
            )
        )

    passed("Deterministic product catalog")


async def verify_login(page, expected):
    await submit_login(page, "", "")

    await expect(
        page.get_by_test_id("login-error")
    ).to_be_visible()

    passed("Empty credentials rejected")

    await submit_login(
        page,
        DEMO_EMAIL,
        "",
    )

    await expect(
        page.get_by_test_id("login-error")
    ).to_be_visible()

    passed("Empty password rejected")

    await submit_login(
        page,
        "invalid-email",
        DEMO_PASSWORD,
    )

    await expect(
        page.get_by_test_id("login-error")
    ).to_be_visible()

    passed("Invalid email format rejected")

    await submit_login(
        page,
        "unknown@example.com",
        DEMO_PASSWORD,
    )

    await expect(
        page.get_by_test_id("login-error")
    ).to_be_visible()

    passed("Unregistered email rejected")

    await submit_login(
        page,
        DEMO_EMAIL,
        DEMO_PASSWORD,
    )

    await expect(
        page.get_by_test_id("login-success")
    ).to_be_visible()

    await expect(
        page.get_by_test_id("logout-button")
    ).to_be_visible()

    passed("Correct credentials accepted")

    await page.get_by_test_id(
        "logout-button"
    ).click()

    await expect(
        page.get_by_test_id("login-button")
    ).to_be_visible()

    passed("Logout works")

    await submit_login(
        page,
        DEMO_EMAIL,
        "IncorrectPassword123!",
    )

    if expected["accepts_wrong_password"]:
        await expect(
            page.get_by_test_id("login-success")
        ).to_be_visible()

        await page.get_by_test_id(
            "logout-button"
        ).click()

        passed(
            "Incorrect password accepted "
            "(expected controlled defect)"
        )

    else:
        await expect(
            page.get_by_test_id("login-error")
        ).to_be_visible()

        await expect(
            page.get_by_test_id("logout-button")
        ).to_have_count(0)

        passed("Incorrect password rejected")


async def verify_search(page, expected):
    search = page.get_by_test_id("search-input")
    cards = page.get_by_test_id("product-card")

    for query in ("Headphones", "HEADPHONES", "headphones"):
        await search.fill(query)

        await expect(cards).to_have_count(
            expected["headphones_search_count"]
        )

        await expect(
            cards.filter(has_text="Headphones")
        ).to_have_count(1)

    passed(
        "Case-insensitive Headphones search: "
        f"{expected['headphones_search_count']} results"
    )

    await search.fill("Wireless Mouse")

    await expect(cards).to_have_count(1)

    await expect(
        cards.filter(has_text="Wireless Mouse")
    ).to_have_count(1)

    passed("Other product searches remain correct")

    await search.fill("nonexistent-product-98765")

    await expect(cards).to_have_count(0)

    await expect(
        page.get_by_text(
            re.compile(
                r"no (matching )?products|no results",
                re.IGNORECASE,
            )
        ).first
    ).to_be_visible()

    passed("Empty search results state")

    await search.clear()

    await expect(cards).to_have_count(4)

    passed("Clearing search restores catalog")


async def verify_cart(page, expected):
    await page.get_by_test_id(
        "add-headphones"
    ).click()

    await assert_cart_count(page, 1)
    await assert_total(page, 500)

    headphones = cart_item(page, "Headphones")

    await expect(headphones).to_have_count(1)

    passed("Add Headphones updates cart")

    await headphones.get_by_test_id(
        "increase-quantity"
    ).click()

    await assert_cart_count(page, 2)

    await assert_total(
        page,
        expected["two_headphones_total"],
    )

    passed(
        "Two Headphones total: "
        f"₹{expected['two_headphones_total']}"
    )

    await page.get_by_test_id(
        "add-mouse"
    ).click()

    await assert_cart_count(page, 3)

    await expect(
        page.get_by_test_id("cart-item")
    ).to_have_count(2)

    await assert_total(
        page,
        expected["mixed_cart_total"],
    )

    passed("Multiple products and quantities")

    await headphones.get_by_test_id(
        "decrease-quantity"
    ).click()

    await assert_cart_count(page, 2)
    await assert_total(page, 1300)

    passed("Decrease quantity")

    mouse = cart_item(page, "Wireless Mouse")

    await mouse.get_by_test_id(
        "remove-item"
    ).click()

    await assert_cart_count(page, 1)
    await assert_total(page, 500)

    await expect(mouse).to_have_count(0)

    passed("Remove one item without affecting another")

    await headphones.get_by_test_id(
        "remove-item"
    ).click()

    await assert_cart_count(page, 0)
    await assert_total(page, 0)

    await expect(
        page.get_by_test_id("cart-item")
    ).to_have_count(0)

    passed("Remove final item and restore empty cart")

    # Verify every product can be added.
    for selector in (
        "add-headphones",
        "add-mouse",
        "add-keyboard",
        "add-smartwatch",
    ):
        await page.get_by_test_id(selector).click()

    await assert_cart_count(page, 4)
    await assert_total(page, 4000)

    await expect(
        page.get_by_test_id("cart-item")
    ).to_have_count(4)

    passed("All four products can be added")


async def verify_context_isolation(
    browser,
    original_page,
    base_url,
    version,
):
    await submit_login(
        original_page,
        DEMO_EMAIL,
        DEMO_PASSWORD,
    )

    await expect(
        original_page.get_by_test_id("login-success")
    ).to_be_visible()

    await assert_cart_count(original_page, 4)

    fresh_context = await browser.new_context()

    try:
        fresh_page = await fresh_context.new_page()

        await open_storefront(
            fresh_page,
            base_url,
            version,
        )

        await verify_initial_state(fresh_page)

        # Confirm the original context is unaffected.
        await expect(
            original_page.get_by_test_id("logout-button")
        ).to_be_visible()

        await assert_cart_count(original_page, 4)

        passed(
            "Fresh browser context resets state "
            "without affecting original context"
        )

    finally:
        await fresh_context.close()


async def verify_about(page, base_url, version, expected):
    about_url = (
        f"{base_url}/api/demo/{version}/about"
    )

    about_link = page.get_by_test_id("about-link")

    await expect(about_link).to_have_attribute(
        "href",
        f"/api/demo/{version}/about",
    )

    async with page.expect_response(
        lambda response: (
            response.url == about_url
            and response.request.is_navigation_request()
        )
    ) as response_info:
        await about_link.click()

    response = await response_info.value

    assert response.status == expected["about_status"], (
        f"Expected HTTP {expected['about_status']}, "
        f"received HTTP {response.status}"
    )

    await expect(page).to_have_url(about_url)

    assert "text/html" in response.headers.get(
        "content-type",
        "",
    )

    passed(
        f"About document returned actual HTTP "
        f"{response.status}"
    )

    await page.get_by_test_id(
        "back-to-shop"
    ).click()

    await expect(page).to_have_url(
        f"{base_url}/demo/{version}"
    )

    await expect(
        page.get_by_test_id("product-card")
    ).to_have_count(4)

    passed("Back to shop navigation")


async def verify_version(browser, base_url, version):
    print(f"\n===== {version.upper()} VERSION =====")

    expected = EXPECTED[version]

    context = await browser.new_context(
        viewport={
            "width": 1440,
            "height": 900,
        }
    )

    try:
        page = await context.new_page()
        page.set_default_timeout(10000)

        javascript_errors = []

        page.on(
            "pageerror",
            lambda error: javascript_errors.append(
                str(error)
            ),
        )

        await open_storefront(page, base_url, version)
        passed("Storefront HTTP 200")

        await verify_initial_state(page)
        passed("Initial logged-out and empty cart state")

        await verify_catalog(page)
        await verify_login(page, expected)
        await verify_search(page, expected)
        await verify_cart(page, expected)

        await verify_context_isolation(
            browser,
            page,
            base_url,
            version,
        )

        await verify_about(
            page,
            base_url,
            version,
            expected,
        )

        assert not javascript_errors, javascript_errors

        passed("No JavaScript runtime errors")

    finally:
        await context.close()


async def verify_shipguard(browser, base_url, api_url):
    print("\n===== SHIPGUARD REGRESSION =====")

    context = await browser.new_context()

    try:
        health = await context.request.get(
            f"{api_url}/api/health"
        )

        assert health.status == 200
        assert (await health.json())["status"] == "ok"

        passed("Backend health endpoint")

        diagnostics = await context.request.get(
            f"{api_url}/api/browser-check",
            timeout=180000,
        )

        assert diagnostics.status == 200

        result = await diagnostics.json()

        assert result["status"] == "passed", result
        assert len(result["assertions"]) == 5

        assert all(
            assertion["passed"]
            for assertion in result["assertions"]
        )

        assert result["duration_ms"] > 0
        assert not result["javascript_errors"]

        passed("Existing browser diagnostics")

        screenshot = await context.request.get(
            api_url + result["screenshot_url"]
        )

        assert screenshot.status == 200

        assert (
            await screenshot.body()
        ).startswith(b"\x89PNG\r\n\x1a\n")

        passed("Existing screenshot evidence")

        page = await context.new_page()

        response = await page.goto(base_url)

        assert response is not None
        assert response.status == 200

        await expect(
            page.get_by_role(
                "button",
                name="Start Scan",
            )
        ).to_be_disabled()

        passed("Start Scan remains disabled")

        for version in ("buggy", "fixed"):
            await page.goto(base_url)

            link = page.get_by_test_id(
                f"open-demo-{version}"
            )

            await expect(link).to_be_visible()
            await link.click()

            await expect(page).to_have_url(
                f"{base_url}/demo/{version}"
            )

            await expect(
                page.get_by_test_id("demo-shop")
            ).to_be_visible()

            passed(f"Dashboard link to {version}")

    finally:
        await context.close()


async def run(args):
    started = time.perf_counter()
    failures = []

    base_url = args.base_url.rstrip("/")
    api_url = args.api_url.rstrip("/")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True
        )

        try:
            for version in ("buggy", "fixed"):
                try:
                    await verify_version(
                        browser,
                        base_url,
                        version,
                    )

                except Exception as error:
                    failures.append(
                        (version, str(error))
                    )

                    print(
                        f"\nFAIL: {version}: {error}",
                        file=sys.stderr,
                    )

            try:
                await verify_shipguard(
                    browser,
                    base_url,
                    api_url,
                )

            except Exception as error:
                failures.append(
                    ("shipguard", str(error))
                )

                print(
                    f"\nFAIL: ShipGuard: {error}",
                    file=sys.stderr,
                )

        finally:
            await browser.close()

    elapsed = time.perf_counter() - started

    print("\n===== VERIFICATION SUMMARY =====")
    print(f"Duration: {elapsed:.2f} seconds")
    print(f"Suites passed: {3 - len(failures)}/3")
    print(f"Suites failed: {len(failures)}")

    if failures:
        for suite, error in failures:
            print(f"\n{suite}: {error}")

        print("\nFAILED: DemoShop verification")
        return 1

    print(
        "\nSUCCESS: All DemoShop and "
        "ShipGuard verification suites passed"
    )

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Verify controlled DemoShop environments."
    )

    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:5173",
        help="Frontend server URL",
    )

    parser.add_argument(
        "--api-url",
        default="http://127.0.0.1:8000",
        help="Backend server URL",
    )

    args = parser.parse_args()

    return asyncio.run(run(args))


if __name__ == "__main__":
    sys.exit(main())
