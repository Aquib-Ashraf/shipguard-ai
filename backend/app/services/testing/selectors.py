import json
import re

from playwright.async_api import (
    Locator,
    Page,
    Error as PlaywrightError,
    TimeoutError as PlaywrightTimeoutError,
)

from app.schemas.test_plan import (
    BrowserSelector,
    SelectorAtom,
)

from app.core.testing_config import testing_config

from app.services.testing.errors import (
    InvalidTestError,
    InconclusiveError,
    ExecutionInfrastructureError,
)


def build_locator(
    root: Page | Locator,
    selector: SelectorAtom,
) -> Locator:

    strategy = selector.strategy
    value = selector.value

    if strategy == "testid":
        return root.get_by_test_id(value)

    if strategy == "role":
        if selector.name is None:
            return root.get_by_role(value)

        return root.get_by_role(
            value,
            name=selector.name,
            exact=True,
        )

    if strategy == "label":
        return root.get_by_label(
            value,
            exact=True,
        )

    if strategy == "id":
        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            value,
        ):
            raise InvalidTestError(
                "invalid_id",
                "The element ID contains unsupported characters.",
            )

        return root.locator(
            f'css=[id={json.dumps(value)}]'
        )

    if strategy == "css":

        # Canonicalize explicitly supported placeholder selectors.
        placeholders = ("Room Id", "Your Name")

        for placeholder in placeholders:
            escaped = "".join(
                chr(92) + format(ord(char), "x") + " "
                for char in placeholder
            )

            if value == f'input[placeholder="{escaped}"]':
                return root.get_by_placeholder(
                    placeholder,
                    exact=True,
                )

        # Do not allow chained selector engines,
        # escaped syntax or positional shortcuts.
        if (
            ">>" in value
            or "\\" in value
            or ":nth-" in value.lower()
            or ":first" in value.lower()
            or ":last" in value.lower()
            or ":visible" in value.lower()
        ):
            raise InvalidTestError(
                "invalid_css_selector",
                "Unsupported CSS selector syntax.",
            )

        return root.locator(
            "css=" + value
        )

    raise InvalidTestError(
        "unsupported_selector",
        "The selector strategy is not supported.",
    )


async def count_matches(
    locator: Locator,
) -> int:

    try:
        return await locator.count()

    except PlaywrightTimeoutError:
        raise InconclusiveError(
            "selector_timeout",
            "The selector could not be evaluated in time.",
        ) from None

    except PlaywrightError as exc:

        message = str(exc).lower()

        if any(
            marker in message
            for marker in (
                "unexpected token",
                "while parsing",
                "invalid selector",
                "unknown engine",
                "not a valid selector",
                "unsupported token",
            )
        ):
            raise InvalidTestError(
                "malformed_selector",
                "The selector syntax is invalid.",
            ) from None

        raise ExecutionInfrastructureError(
            "selector_evaluation_failed",
            "The browser could not evaluate the selector.",
        ) from None


async def resolve_locator(
    page: Page,
    selector: BrowserSelector,
) -> Locator:

    root = page

    if selector.scope is not None:

        scope = build_locator(
            page,
            selector.scope,
        )

        count = await count_matches(scope)

        if count > 1:
            raise InvalidTestError(
                "ambiguous_scope",
                "The selector scope matches multiple elements.",
            )

        if count == 0:
            raise InconclusiveError(
                "missing_scope",
                "The selector scope could not be located.",
            )

        root = scope

    return build_locator(
        root,
        selector,
    )


async def require_unique(
    locator: Locator,
    *,
    wait: bool = False,
) -> Locator:

    count = await count_matches(locator)

    if count == 0 and wait:

        try:
            await locator.wait_for(
                state="attached",
                timeout=testing_config.action_timeout_ms,
            )

        except PlaywrightTimeoutError:
            pass

        except PlaywrightError as exc:

            if "strict mode violation" not in str(exc).lower():
                raise ExecutionInfrastructureError(
                    "selector_wait_failed",
                    "The browser could not locate the element.",
                ) from None

        count = await count_matches(locator)

    if count > 1:
        raise InvalidTestError(
            "ambiguous_selector",
            "The selector matches multiple elements.",
        )

    if count == 0:
        raise InconclusiveError(
            "element_not_found",
            "The intended element could not be located.",
        )

    return locator
