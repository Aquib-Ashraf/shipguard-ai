import asyncio

from playwright.async_api import expect

from app.services.testing.browser_session import (
    suite_browser,
    test_browser_session,
)

from app.services.testing.navigation import (
    navigate,
)

from app.services.testing.errors import (
    InvalidTestError,
)


ORIGIN = "http://127.0.0.1:5173"


async def verify_version(
    browser,
    version,
    expected_about_status,
):

    target = f"{ORIGIN}/demo/{version}"

    print(f"\nVerifying {version}", flush=True)

    async with test_browser_session(
        browser,
        target,
    ) as session:

        page = session.page

        status = await navigate(
            page,
            target,
            ".",
            session.evidence,
            session.navigation,
        )

        assert status == 200

        print("PASS: Initial navigation")

        await expect(
            page.get_by_test_id("cart-count")
        ).to_have_text("0")

        await page.get_by_test_id(
            "add-headphones"
        ).click()

        await expect(
            page.get_by_test_id("cart-count")
        ).to_have_text("1")

        print("PASS: First context has cart state")

    assert len(browser.contexts) == 0

    print("PASS: First context closed")

    async with test_browser_session(
        browser,
        target,
    ) as session:

        page = session.page

        await navigate(
            page,
            target,
            ".",
            session.evidence,
            session.navigation,
        )

        await expect(
            page.get_by_test_id("cart-count")
        ).to_have_text("0")

        await expect(
            page.get_by_test_id("login-button")
        ).to_be_visible()

        print("PASS: Fresh isolated application state")

        async with page.expect_response(
            lambda response: (
                response.request.is_navigation_request()
                and response.url
                == f"{ORIGIN}/api/demo/{version}/about"
            ),
            timeout=15000,
        ) as response_info:

            await page.get_by_test_id(
                "about-link"
            ).click()

        response = await response_info.value

        await page.wait_for_load_state(
            "domcontentloaded"
        )

        assert response.status == expected_about_status

        assert (
            session.navigation.http_status
            == expected_about_status
        )

        assert session.navigation.url == page.url

        print(
            "PASS: Actual About HTTP status:",
            response.status,
        )

        assert not session.evidence.navigation_blocked

        await navigate(
            page,
            target,
            ".",
            session.evidence,
            session.navigation,
        )

        assert session.navigation.http_status == 200

        print("PASS: Authorized return navigation")

        try:
            await navigate(
                page,
                target,
                "https://example.com",
                session.evidence,
                session.navigation,
            )

        except InvalidTestError:

            print("PASS: Unauthorized navigation rejected")

        else:
            raise AssertionError(
                "Unauthorized navigation was allowed"
            )

    assert len(browser.contexts) == 0

    print("PASS: Second context closed")


async def main():

    print("Launching shared Chromium instance")

    async with suite_browser() as browser:

        await verify_version(
            browser,
            "buggy",
            404,
        )

        await verify_version(
            browser,
            "fixed",
            200,
        )

        target = f"{ORIGIN}/demo/fixed"

        # Verify that exceptions also close contexts.
        try:
            async with test_browser_session(
                browser,
                target,
            ):
                raise RuntimeError(
                    "Controlled cleanup verification"
                )

        except RuntimeError:
            pass

        assert len(browser.contexts) == 0

        print("\nPASS: Context cleanup after exception")

        assert browser.is_connected()

    assert not browser.is_connected()

    print("PASS: Shared browser closed")

    print(
        "\nSUCCESS: Testing browser foundation verified"
    )


if __name__ == "__main__":
    asyncio.run(main())
