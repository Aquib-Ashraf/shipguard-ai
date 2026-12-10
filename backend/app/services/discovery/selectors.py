import re

from playwright.async_api import (
    ElementHandle,
    Locator,
    Page,
)

from app.schemas.discovery import (
    DiscoveredElement,
    ElementSelector,
)


INTERACTIVE_QUERY = ",".join((
    "button",
    'input:not([type="hidden"])',
    "textarea",
    "select",
    "a[href]",
    '[role="button"]',
    '[role="link"]',
    '[role="checkbox"]',
    '[role="radio"]',
    '[role="switch"]',
    '[role="combobox"]',
    '[role="textbox"]',
    '[role="tab"]',
    '[contenteditable="true"]',
))


SAFE_ROLES = frozenset({
    "button",
    "link",
    "textbox",
    "searchbox",
    "checkbox",
    "radio",
    "switch",
    "combobox",
    "listbox",
    "slider",
    "spinbutton",
    "tab",
})


def css_attribute(
    attribute: str,
    value: str,
) -> str:
    escaped = "".join(
        "\\" + format(ord(char), "x") + " "
        for char in value
    )

    return f'[{attribute}="{escaped}"]'


def resolve_selector(
    page: Page,
    selector: ElementSelector,
) -> Locator:
    root = (
        page.locator(selector.scope)
        if selector.scope
        else page
    )

    if selector.strategy == "testid":
        locator = root.get_by_test_id(
            selector.value
        )

    elif selector.strategy == "role":
        locator = root.get_by_role(
            selector.role or selector.value,
            name=selector.name,
            exact=selector.exact,
        )

    elif selector.strategy == "label":
        locator = root.get_by_label(
            selector.value,
            exact=selector.exact,
        )

    elif selector.strategy == "id":
        locator = root.locator(
            css_attribute("id", selector.value)
        )

    else:
        locator = root.locator(selector.value)

    if selector.index is not None:
        locator = locator.nth(selector.index)

    return locator


async def verify_selector(
    page: Page,
    selector: ElementSelector,
    expected: ElementHandle,
) -> bool:
    try:
        locator = resolve_selector(
            page,
            selector,
        )

        count = await locator.count()

        selector.match_count = count

        if count != 1:
            return False

        matches = await locator.evaluate(
            "(element, expected) => element === expected",
            expected,
            timeout=1000,
        )

        selector.verified = bool(matches)

        return selector.verified

    except Exception:
        return False


async def get_parent_scope(
    handle: ElementHandle,
) -> str | None:
    parent = await handle.evaluate(
        """
        element => {
            const parent = element.parentElement?.closest(
                "[data-testid]"
            );

            if (!parent) return null;

            return {
                test_id: parent.getAttribute(
                    "data-testid"
                ),
                product_id: parent.getAttribute(
                    "data-product-id"
                ),
                id: parent.id || null
            };
        }
        """
    )

    if not parent or not parent["test_id"]:
        return None

    scope = css_attribute(
        "data-testid",
        parent["test_id"],
    )

    if parent["product_id"]:
        scope += css_attribute(
            "data-product-id",
            parent["product_id"],
        )

    elif parent["id"]:
        scope += css_attribute(
            "id",
            parent["id"],
        )

    return scope


async def generate_selector(
    page: Page,
    element: DiscoveredElement,
    handle: ElementHandle,
) -> ElementSelector | None:
    candidates = []

    if element.test_id:
        candidates.append(
            ElementSelector(
                strategy="testid",
                value=element.test_id,
            )
        )

        scope = await get_parent_scope(handle)

        if scope:
            candidates.append(
                ElementSelector(
                    strategy="testid",
                    value=element.test_id,
                    scope=scope,
                )
            )

    if (
        element.role in SAFE_ROLES
        and element.accessible_label
    ):
        candidates.append(
            ElementSelector(
                strategy="role",
                value=element.role,
                role=element.role,
                name=element.accessible_label,
            )
        )

    if (
        element.accessible_label
        and element.element_type in {
            "input",
            "textarea",
            "select",
        }
    ):
        candidates.append(
            ElementSelector(
                strategy="label",
                value=element.accessible_label,
            )
        )

    if element.id:
        candidates.append(
            ElementSelector(
                strategy="id",
                value=element.id,
            )
        )

    if re.fullmatch(
        r"[a-z][a-z0-9-]*",
        element.tag,
    ):
        for attribute, value in (
            ("name", element.name),
            ("placeholder", element.placeholder),
        ):
            if value:
                candidates.append(
                    ElementSelector(
                        strategy="css",
                        value=(
                            element.tag +
                            css_attribute(
                                attribute,
                                value,
                            )
                        ),
                    )
                )

    for candidate in candidates:
        if await verify_selector(
            page,
            candidate,
            handle,
        ):
            return candidate

    # Indexed fallback for repeated elements.
    # Never accept an index without verifying identity.
    for candidate in candidates:
        locator = resolve_selector(
            page,
            candidate,
        )

        count = await locator.count()

        if not 1 < count <= 100:
            continue

        for index in range(count):
            indexed = candidate.model_copy(
                update={
                    "index": index,
                    "verified": False,
                    "match_count": 0,
                }
            )

            if await verify_selector(
                page,
                indexed,
                handle,
            ):
                return indexed

    return None
