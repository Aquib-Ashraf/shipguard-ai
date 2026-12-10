import unittest

from app.services.browser import browser_service

from app.services.discovery.extractor import (
    extract_page,
)

from app.services.discovery.selectors import (
    resolve_selector,
)

from app.services.discovery.sanitizer import (
    sanitize_text,
)


FIXTURE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Discovery Fixture</title>
</head>
<body>
    <h1>Test Store</h1>
    <h2>Account</h2>

    <form id="login-form">
        <label for="email">Email</label>
        <input
            id="email"
            name="email"
            type="email"
            data-testid="email-input"
            required
        >

        <label for="password">Password</label>
        <input
            id="password"
            type="password"
            data-testid="password-input"
            value="PRIVATE_PASSWORD_123"
        >

        <button
            data-testid="login-button"
            type="submit"
        >Login</button>
    </form>

    <label for="search">Search products</label>
    <input
        id="search"
        type="search"
        placeholder="Search"
    >

    <section
        data-testid="product-card"
        data-product-id="one"
    >
        <h2>Product One</h2>
        <button data-testid="add-item">Add</button>
    </section>

    <section
        data-testid="product-card"
        data-product-id="two"
    >
        <h2>Product Two</h2>
        <button data-testid="add-item">Add</button>
    </section>

    <button disabled>Unavailable</button>

    <button style="display:none">
        HIDDEN_BUTTON
    </button>

    <p hidden>HIDDEN_SECRET_TEXT</p>

    <label for="category">Category</label>
    <select id="category">
        <option>Electronics</option>
        <option>Accessories</option>
        <option disabled>Unavailable category</option>
    </select>

    <a
        href="/about"
        data-testid="about-link"
    >About</a>

    <img
        alt="Sample product"
        width="20"
        height="20"
        src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
    >

    <img
        alt="Broken product"
        width="20"
        height="20"
        src="data:image/png;base64,invalid"
    >
</body>
</html>
"""


class DiscoveryExtractorTests(
    unittest.IsolatedAsyncioTestCase
):
    async def inspect(self, callback):
        async with browser_service.session() as session:
            page = session.page

            await page.set_content(
                FIXTURE,
                wait_until="load",
            )

            result = await extract_page(page)

            await callback(page, result)

    async def test_headings_and_visible_text(self):
        async def check(page, result):
            self.assertIn(
                "Test Store",
                result.visible_text,
            )

            self.assertTrue(
                any(
                    item.level == 1
                    and item.text == "Test Store"
                    for item in result.headings
                )
            )

        await self.inspect(check)

    async def test_login_fields(self):
        async def check(page, result):
            by_testid = {
                item.test_id: item
                for item in result.elements
            }

            email = by_testid["email-input"]
            password = by_testid["password-input"]

            self.assertEqual(
                email.input_type,
                "email",
            )

            self.assertEqual(
                email.accessible_label,
                "Email",
            )

            self.assertTrue(email.required)

            self.assertEqual(
                password.input_type,
                "password",
            )

            self.assertIn(
                "login-button",
                by_testid,
            )

        await self.inspect(check)

    async def test_password_value_excluded(self):
        async def check(page, result):
            self.assertNotIn(
                "PRIVATE_PASSWORD_123",
                repr(result),
            )

        await self.inspect(check)

    async def test_hidden_content_excluded(self):
        async def check(page, result):
            self.assertNotIn(
                "HIDDEN_SECRET_TEXT",
                result.visible_text,
            )

            self.assertFalse(
                any(
                    item.text == "HIDDEN_BUTTON"
                    for item in result.elements
                )
            )

        await self.inspect(check)

    async def test_disabled_state(self):
        async def check(page, result):
            element = next(
                item
                for item in result.elements
                if item.text == "Unavailable"
            )

            self.assertTrue(element.disabled)

        await self.inspect(check)

    async def test_repeated_selectors(self):
        async def check(page, result):
            buttons = [
                item
                for item in result.elements
                if item.test_id == "add-item"
            ]

            self.assertEqual(len(buttons), 2)

            parents = set()

            for button in buttons:
                self.assertIsNotNone(
                    button.selector
                )

                self.assertTrue(
                    button.selector.verified
                )

                self.assertEqual(
                    button.selector.match_count,
                    1,
                )

                locator = resolve_selector(
                    page,
                    button.selector,
                )

                parent = await locator.evaluate(
                    """
                    element => element.closest(
                        '[data-product-id]'
                    ).getAttribute('data-product-id')
                    """
                )

                parents.add(parent)

            self.assertEqual(
                parents,
                {"one", "two"},
            )

        await self.inspect(check)

    async def test_unique_testid_preferred(self):
        async def check(page, result):
            email = next(
                item
                for item in result.elements
                if item.test_id == "email-input"
            )

            self.assertEqual(
                email.selector.strategy,
                "testid",
            )

            self.assertTrue(
                email.selector.verified
            )

        await self.inspect(check)

    async def test_forms(self):
        async def check(page, result):
            self.assertEqual(
                result.counts.forms,
                1,
            )

            form = result.forms[0]

            self.assertEqual(
                form.id,
                "login-form",
            )

            self.assertEqual(
                len(form.field_element_ids),
                3,
            )

        await self.inspect(check)

    async def test_select_options(self):
        async def check(page, result):
            self.assertEqual(
                result.counts.selects,
                1,
            )

            options = result.selects[0].options

            self.assertEqual(
                len(options),
                3,
            )

            self.assertEqual(
                options[0].label,
                "Electronics",
            )

            self.assertTrue(
                options[2].disabled
            )

        await self.inspect(check)

    async def test_image_loading(self):
        async def check(page, result):
            images = {
                image.alt: image
                for image in result.images
            }

            self.assertEqual(
                images["Sample product"].loading_status,
                "loaded",
            )

            self.assertEqual(
                images["Broken product"].loading_status,
                "failed",
            )

        await self.inspect(check)

    async def test_links(self):
        async def check(page, result):
            link = next(
                item
                for item in result.links
                if item.test_id == "about-link"
            )

            self.assertEqual(
                link.text,
                "About",
            )

            self.assertTrue(
                link.selector.verified
            )

        await self.inspect(check)

    async def test_counts(self):
        async def check(page, result):
            self.assertEqual(
                result.counts.buttons,
                4,
            )

            self.assertEqual(
                result.counts.inputs,
                3,
            )

            self.assertEqual(
                result.counts.links,
                1,
            )

            self.assertEqual(
                result.counts.images,
                2,
            )

        await self.inspect(check)


class DiscoverySanitizerTests(unittest.TestCase):
    def test_bearer_token_redacted(self):
        result = sanitize_text(
            "Bearer abc123secret"
        )

        self.assertNotIn(
            "abc123secret",
            result,
        )

    def test_password_assignment_redacted(self):
        result = sanitize_text(
            "password=MyPrivatePassword"
        )

        self.assertNotIn(
            "MyPrivatePassword",
            result,
        )

    def test_text_limit(self):
        self.assertEqual(
            len(sanitize_text("a" * 100, 20)),
            20,
        )


if __name__ == "__main__":
    unittest.main()
