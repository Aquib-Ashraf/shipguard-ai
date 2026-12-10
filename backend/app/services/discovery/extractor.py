from dataclasses import asdict, dataclass, field
from pathlib import Path

from playwright.async_api import Page

from app.core.discovery_config import discovery_settings

from app.schemas.discovery import (
    DiscoveredElement,
    DiscoveredForm,
    DiscoveredHeading,
    DiscoveredImage,
    DiscoveredLink,
    DiscoveredSelect,
    DiscoveryCounts,
)

from app.services.discovery.sanitizer import (
    sanitize_data,
)

from app.services.discovery.selectors import (
    INTERACTIVE_QUERY,
    generate_selector,
)


DOM_SCRIPT = (
    Path(__file__).with_name("dom.js")
).read_text(encoding="utf-8")


@dataclass
class ExtractionResult:
    counts: DiscoveryCounts = field(
        default_factory=DiscoveryCounts
    )

    headings: list[DiscoveredHeading] = field(
        default_factory=list
    )

    elements: list[DiscoveredElement] = field(
        default_factory=list
    )

    visible_text: str = ""

    links: list[DiscoveredLink] = field(
        default_factory=list
    )

    images: list[DiscoveredImage] = field(
        default_factory=list
    )

    forms: list[DiscoveredForm] = field(
        default_factory=list
    )

    selects: list[DiscoveredSelect] = field(
        default_factory=list
    )

    truncated: bool = False


async def extract_page(
    page: Page,
) -> ExtractionResult:
    settings = discovery_settings

    limits = {
        key: value
        for key, value in asdict(settings).items()
        if key.startswith("max_")
    }

    raw = await page.evaluate(
        DOM_SCRIPT,
        limits,
    )

    raw = sanitize_data(raw)

    result = ExtractionResult(
        headings=[
            DiscoveredHeading.model_validate(item)
            for item in raw["headings"]
        ],
        elements=[
            DiscoveredElement.model_validate(item)
            for item in raw["elements"]
        ],
        visible_text=raw["visible_text"],
        images=[
            DiscoveredImage.model_validate(item)
            for item in raw["images"]
        ],
        forms=[
            DiscoveredForm.model_validate(item)
            for item in raw["forms"]
        ],
        selects=[
            DiscoveredSelect.model_validate(item)
            for item in raw["selects"]
        ],
        truncated=raw["truncated"],
    )

    handles = await page.query_selector_all(
        INTERACTIVE_QUERY
    )

    try:
        visible_handles = []

        for handle in handles:
            is_visible = await handle.evaluate(
                """
                element => {
                    if (!element.isConnected) {
                        return false;
                    }

                    if (element.closest(
                        '[hidden], ' +
                        '[aria-hidden="true"], [inert]'
                    )) {
                        return false;
                    }

                    const style = getComputedStyle(
                        element
                    );

                    const rect =
                        element.getBoundingClientRect();

                    return (
                        style.visibility !== "hidden" &&
                        style.visibility !== "collapse" &&
                        style.display !== "none" &&
                        rect.width > 0 &&
                        rect.height > 0
                    );
                }
                """
            )

            if is_visible:
                visible_handles.append(handle)

            if (
                len(visible_handles)
                >= settings.max_elements
            ):
                break

        if len(visible_handles) != len(result.elements):
            raise RuntimeError(
                "Page structure changed during extraction"
            )

        for element, handle in zip(
            result.elements,
            visible_handles,
        ):
            # Check that identifying attributes still match.
            current = await handle.evaluate(
                """
                element => ({
                    tag: element.tagName.toLowerCase(),
                    test_id: element.getAttribute(
                        "data-testid"
                    ),
                    id: element.id || null
                })
                """
            )

            if (
                current["tag"] != element.tag
                or current["test_id"] != element.test_id
                or current["id"] != element.id
            ):
                continue

            element.selector = await generate_selector(
                page,
                element,
                handle,
            )

    finally:
        for handle in handles:
            await handle.dispose()

    by_id = {
        item.element_id: item
        for item in result.elements
    }

    for item in raw["links"]:
        related = by_id.get(
            item.get("element_id")
        )

        link = DiscoveredLink.model_validate(item)

        if related:
            link.selector = related.selector

        result.links.append(link)

    result.counts = DiscoveryCounts(
        buttons=sum(
            item.element_type == "button"
            or item.role == "button"
            for item in result.elements
        ),
        inputs=sum(
            item.element_type in {
                "input",
                "textarea",
            }
            for item in result.elements
        ),
        links=len(result.links),
        images=len(result.images),
        forms=len(result.forms),
        selects=len(result.selects),
    )

    return result
