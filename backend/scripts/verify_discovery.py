import asyncio
import re
from urllib.parse import urlsplit

from playwright.async_api import async_playwright, expect


BASE_URL = "http://127.0.0.1:5173"
API_URL = "http://127.0.0.1:8000"

EXPECTED_TEST_IDS = {
    "email-input",
    "password-input",
    "login-button",
    "search-input",
    "add-headphones",
    "add-mouse",
    "add-keyboard",
    "add-smartwatch",
    "about-link",
}

PRODUCT_CONTROLS = {
    "add-headphones": "Headphones",
    "add-mouse": "Wireless Mouse",
    "add-keyboard": "Keyboard",
    "add-smartwatch": "Smartwatch",
}

SCREENSHOT_PATTERN = re.compile(
    r"^/artifacts/screenshots/"
    r"discovery-[a-zA-Z0-9-]+\.png$"
)


def passed(message):
    print(f"PASS: {message}", flush=True)


async def discover(request, target):
    response = await request.post(
        f"{API_URL}/api/discover",
        data={"url": target},
        timeout=120000,
    )

    data = await response.json()

    assert response.status == 200, data
    assert data["status"] == "success", data
    assert data["error"] is None
    assert data["target_url"] == target
    assert data["final_url"] == target
    assert data["http_status"] == 200
    assert data["duration_ms"] > 0

    return data


def resolve_selector(page, selector):
    root = page

    if selector.get("scope"):
        root = page.locator(selector["scope"])

    strategy = selector["strategy"]
    value = selector["value"]
    exact = selector.get("exact", True)

    if strategy == "testid":
        locator = root.get_by_test_id(value)

    elif strategy == "role":
        options = {"exact": exact}

        if selector.get("name") is not None:
            options["name"] = selector["name"]

        locator = root.get_by_role(
            selector.get("role") or value,
            **options,
        )

    elif strategy == "label":
        locator = root.get_by_label(
            value,
            exact=exact,
        )

    elif strategy == "id":
        escaped = (
            value.replace("\\", "\\\\")
            .replace('"', '\\"')
        )

        locator = root.locator(
            f'[id="{escaped}"]'
        )

    elif strategy == "css":
        locator = root.locator(value)

    else:
        raise AssertionError(
            f"Unsupported selector strategy: {strategy}"
        )

    if selector.get("index") is not None:
        locator = locator.nth(selector["index"])

    return locator


async def verify_selectors(page, data):
    verified = 0

    for element in data["elements"]:
        selector = element.get("selector")

        if not selector or not selector.get("verified"):
            continue

        locator = resolve_selector(page, selector)

        assert await locator.count() == 1, selector

        actual = await locator.evaluate(
            """
            element => ({
                tag: element.tagName.toLowerCase(),
                test_id: element.getAttribute("data-testid"),
                id: element.id || null,
                name: element.getAttribute("name"),
                input_type: element.tagName === "INPUT"
                    ? element.type
                    : null
            })
            """
        )

        assert actual["tag"] == element["tag"], (
            element, actual
        )

        if element.get("test_id"):
            assert (
                actual["test_id"] == element["test_id"]
            ), element

        if element.get("id"):
            assert actual["id"] == element["id"], element

        if element.get("name"):
            assert (
                actual["name"] == element["name"]
            ), element

        if element.get("input_type"):
            assert (
                actual["input_type"]
                == element["input_type"]
            ), element

        if element.get("visible"):
            await expect(locator).to_be_visible()

        if element.get("disabled"):
            await expect(locator).to_be_disabled()

        verified += 1

    assert verified > 0

    passed(
        f"{verified} verified selectors independently resolved"
    )


async def verify_product_relationships(page, data):
    elements = {
        element.get("test_id"): element
        for element in data["elements"]
        if element.get("test_id")
    }

    for test_id, product in PRODUCT_CONTROLS.items():
        element = elements[test_id]

        selector = element["selector"]

        assert selector["verified"], element

        locator = resolve_selector(page, selector)

        card = page.get_by_test_id(
            "product-card"
        ).filter(
            has=page.get_by_role(
                "heading",
                name=product,
                exact=True,
            )
        )

        await expect(card).to_have_count(1)

        expected = card.get_by_test_id(test_id)

        await expect(expected).to_have_count(1)

        handle = await expected.element_handle()

        try:
            same_element = await locator.evaluate(
                "(element, expected) => element === expected",
                handle,
            )

            assert same_element, product

        finally:
            await handle.dispose()

        passed(f"Correct product relationship: {product}")


async def verify_screenshot(request, data):
    path = data["screenshot_url"]

    assert path, "Missing screenshot URL"

    assert SCREENSHOT_PATTERN.fullmatch(path), path

    response = await request.get(
        f"{API_URL}{path}"
    )

    assert response.status == 200

    assert response.headers.get(
        "content-type", ""
    ).startswith("image/png")

    content = await response.body()

    assert content.startswith(
        b"\x89PNG\r\n\x1a\n"
    )

    assert len(content) > 100

    passed(
        f"Valid PNG screenshot ({len(content)} bytes)"
    )

    return path


async def verify_version(browser, request, version):
    print(f"\nDiscovering {version} DemoShop...", flush=True)

    target = f"{BASE_URL}/demo/{version}"

    data = await discover(request, target)

    passed("Discovery API contract")

    elements = data["elements"]

    discovered_ids = {
        element.get("test_id")
        for element in elements
    }

    missing = EXPECTED_TEST_IDS - discovered_ids

    assert not missing, f"Missing test IDs: {missing}"

    passed("Required interactive elements discovered")

    assert data["counts"]["buttons"] >= 5
    assert data["counts"]["inputs"] >= 3
    assert data["counts"]["links"] >= 1
    assert data["counts"]["forms"] >= 1

    passed("Expected element categories present")

    assert not data["javascript_errors"], (
        data["javascript_errors"]
    )

    passed("No JavaScript runtime errors")

    context = await browser.new_context()

    try:
        page = await context.new_page()

        response = await page.goto(
            target,
            wait_until="domcontentloaded",
        )

        assert response.status == data["http_status"]

        await expect(
            page.get_by_test_id("demo-shop")
        ).to_be_visible()

        assert await page.title() == data["page_title"]

        passed("Observed page metadata matches")

        await verify_selectors(page, data)

        await verify_product_relationships(page, data)

        about = page.get_by_test_id("about-link")

        expected_about = f"/api/demo/{version}/about"

        assert await about.get_attribute(
            "href"
        ) == expected_about

        assert any(
            urlsplit(link.get("href") or "").path
            == expected_about
            for link in data["links"]
        )

        passed("About navigation link extracted")

        password = next(
            element for element in elements
            if element.get("test_id") == "password-input"
        )

        assert password["input_type"] == "password"

        assert "value" not in password

        passed("Password input metadata excludes its value")

    finally:
        await context.close()

    screenshot = await verify_screenshot(
        request,
        data,
    )

    print("Counts:", data["counts"])
    print("Duration:", data["duration_ms"], "ms")

    return screenshot


async def verify_rejected_targets(request):
    print("\nVerifying unauthorized targets...")

    targets = [
        ("not-a-url", {400, 422}),
        ("https://example.com", {403}),
        ("http://127.0.0.1:5173/", {403}),
        ("http://127.0.0.1:5173/demo/unknown", {403}),
        ("http://127.0.0.1:8000/docs", {403}),
        ("http://127.0.0.1:8000/api/health", {403}),
        ("file:///etc/passwd", {400, 403, 422}),
        ("javascript:alert(1)", {400, 403, 422}),
        ("data:text/html,hello", {400, 403, 422}),
        (
            "http://127.0.0.1:5173.evil.example/demo/fixed",
            {400, 403, 422},
        ),
    ]

    for target, statuses in targets:
        response = await request.post(
            f"{API_URL}/api/discover",
            data={"url": target},
            timeout=10000,
        )

        data = await response.json()

        assert response.status in statuses, (
            target,
            response.status,
            data,
        )

        assert data["status"] == "error", data
        assert data["error"], data
        assert not data.get("screenshot_url")
        assert not data.get("elements")

        passed(
            f"Rejected {target} (HTTP {response.status})"
        )


async def main():
    print("Starting discovery verification...", flush=True)

    async with async_playwright() as playwright:
        request = await playwright.request.new_context()

        try:
            browser = await playwright.chromium.launch(
                headless=True,
                timeout=30000,
            )

            try:
                first = await verify_version(
                    browser,
                    request,
                    "buggy",
                )

                second = await verify_version(
                    browser,
                    request,
                    "fixed",
                )

                assert first != second

                passed("Unique screenshot paths")

                await verify_rejected_targets(request)

                third = await verify_version(
                    browser,
                    request,
                    "fixed",
                )

                assert third not in {first, second}

                passed(
                    "Repeated discovery and recovery"
                )

            finally:
                await browser.close()

        finally:
            await request.dispose()

    print(
        "\nSUCCESS: Discovery verification passed",
        flush=True,
    )


if __name__ == "__main__":
    asyncio.run(main())
