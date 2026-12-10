import json
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit, urljoin

from pydantic import BaseModel


MAX_CONTEXT_BYTES = 48000
MAX_ELEMENTS = 100
MAX_LINKS = 40
MAX_HEADINGS = 30
MAX_FORMS = 20
MAX_SELECTS = 20
MAX_TEXT_LENGTH = 300
MAX_SELECTOR_LENGTH = 300
MAX_REQUIREMENTS_LENGTH = 4000


class ContextBuildError(ValueError):
    pass


def as_mapping(value: Any) -> dict:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")

    if isinstance(value, Mapping):
        return dict(value)

    return {}


def clean_text(
    value: Any,
    limit: int = MAX_TEXT_LENGTH,
) -> str:
    if not isinstance(value, str):
        return ""

    value = re.sub(
        r"[\x00-\x1f\x7f]",
        " ",
        value,
    )

    value = re.sub(r"\s+", " ", value)

    return value.strip()[:limit]


def clean_scalar(value: Any) -> Any:
    if isinstance(value, str):
        return clean_text(value)

    if isinstance(value, (bool, int)):
        return value

    return None


def compact_fields(
    source: dict,
    fields: tuple[str, ...],
) -> dict:
    result = {}

    for field in fields:
        value = clean_scalar(source.get(field))

        if value is not None and value != "":
            result[field] = value

    return result


def compact_selector(value: Any) -> dict | None:
    selector = as_mapping(value)

    if not selector:
        return None

    strategy = clean_text(
        selector.get("strategy"),
        40,
    )

    selector_value = clean_text(
        selector.get("value"),
        MAX_SELECTOR_LENGTH + 1,
    )

    if (
        not strategy
        or not selector_value
        or len(selector_value) > MAX_SELECTOR_LENGTH
    ):
        return None

    result = {
        "strategy": strategy,
        "value": selector_value,
    }

    for field in (
        "role",
        "name",
        "exact",
        "verified",
        "match_count",
        "index",
    ):
        item = clean_scalar(selector.get(field))

        if item is not None and item != "":
            result[field] = item

    scope = selector.get("scope")

    if isinstance(scope, str):
        result["scope"] = clean_text(
            scope,
            MAX_SELECTOR_LENGTH,
        )

    elif isinstance(scope, Mapping):
        compact_scope = compact_fields(
            dict(scope),
            (
                "strategy",
                "value",
                "role",
                "name",
                "exact",
            ),
        )

        if compact_scope:
            result["scope"] = compact_scope

    return result


def compact_element(value: Any) -> dict | None:
    element = as_mapping(value)

    if not element:
        return None

    if element.get("visible") is False:
        return None

    result = compact_fields(
        element,
        (
            "element_id",
            "element_type",
            "tag",
            "text",
            "accessible_label",
            "id",
            "name",
            "placeholder",
            "input_type",
            "test_id",
            "role",
            "aria_label",
            "aria_expanded",
            "aria_checked",
            "required",
            "disabled",
            "visible",
            "form_id",
            "parent_test_id",
            "parent_text",
        ),
    )

    selector = compact_selector(
        element.get("selector")
    )

    if selector is not None:
        result["selector"] = selector

    return result or None


def safe_link_path(
    href: Any,
    target_url: str,
) -> str | None:
    if not isinstance(href, str):
        return None

    if (
        not href
        or len(href) > 2048
        or href != href.strip()
        or "\\" in href
        or "%" in href
        or any(ord(char) < 32 for char in href)
    ):
        return None

    try:
        target = urlsplit(target_url)
        destination = urlsplit(
            urljoin(target_url, href)
        )

        if destination.scheme not in ("http", "https"):
            return None

        if (
            destination.scheme != target.scheme
            or destination.netloc != target.netloc
            or destination.username is not None
            or destination.password is not None
            or destination.query
        ):
            return None

        path = destination.path or "/"

        if any(
            segment in (".", "..")
            for segment in path.split("/")
        ):
            return None

        if destination.fragment:
            path += "#" + destination.fragment

        if len(path) > MAX_SELECTOR_LENGTH:
            return None

        return path

    except ValueError:
        return None


def compact_link(
    value: Any,
    target_url: str,
) -> dict | None:
    link = as_mapping(value)

    if not link:
        return None

    result = compact_fields(
        link,
        (
            "element_id",
            "text",
            "accessible_label",
            "test_id",
            "title",
            "visible",
        ),
    )

    if link.get("visible") is False:
        return None

    href = (
        link.get("href")
        or link.get("url")
        or link.get("resolved_url")
    )

    path = safe_link_path(
        href,
        target_url,
    )

    if path is not None:
        result["path"] = path
    else:
        result["navigation_unverified"] = True

    selector = compact_selector(
        link.get("selector")
    )

    if selector:
        result["selector"] = selector

    return result or None


def compact_heading(value: Any) -> dict | None:
    if isinstance(value, str):
        text = clean_text(value)

        return {"text": text} if text else None

    heading = as_mapping(value)

    result = compact_fields(
        heading,
        (
            "level",
            "tag",
            "text",
            "accessible_label",
        ),
    )

    return result or None


def compact_form(value: Any) -> dict | None:
    form = as_mapping(value)

    if not form:
        return None

    result = compact_fields(
        form,
        (
            "form_id",
            "element_id",
            "id",
            "name",
            "test_id",
            "method",
            "accessible_label",
            "text",
        ),
    )

    selector = compact_selector(
        form.get("selector")
    )

    if selector:
        result["selector"] = selector

    fields = []

    for item in (
        form.get("fields")
        or form.get("inputs")
        or []
    )[:30]:
        if isinstance(item, str):
            fields.append(clean_text(item, 100))
            continue

        compact = compact_element(item)

        if compact:
            fields.append(compact)

    if fields:
        result["fields"] = fields

    return result or None


def compact_select(value: Any) -> dict | None:
    select = as_mapping(value)

    result = compact_element(select)

    if not result:
        return None

    options = []

    for item in (select.get("options") or [])[:30]:
        if isinstance(item, str):
            options.append(clean_text(item))
            continue

        option = compact_fields(
            as_mapping(item),
            (
                "text",
                "label",
                "disabled",
            ),
        )

        if option:
            options.append(option)

    if options:
        result["options"] = options

    return result


def compact_collection(
    values: Any,
    converter,
    limit: int,
) -> list[dict]:
    if not isinstance(values, list):
        return []

    result = []

    for value in values:
        compact = converter(value)

        if compact:
            result.append(compact)

        if len(result) >= limit:
            break

    return result


def serialize_context(context: dict) -> str:
    return json.dumps(
        context,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def context_size(context: dict) -> int:
    return len(
        serialize_context(context).encode("utf-8")
    )


def enforce_context_budget(context: dict) -> None:
    website = context["website_data"]

    while context_size(context) > MAX_CONTEXT_BYTES:
        context["context_truncated"] = True

        candidates = [
            key
            for key in (
                "elements",
                "links",
                "forms",
                "selects",
                "headings",
            )
            if website.get(key)
        ]

        if not candidates:
            raise ContextBuildError(
                "Discovery context exceeds size limit"
            )

        largest = max(
            candidates,
            key=lambda key: len(
                json.dumps(
                    website[key],
                    ensure_ascii=False,
                ).encode("utf-8")
            ),
        )

        website[largest].pop()


def build_discovery_context(
    discovery: BaseModel | Mapping,
    expected_functionality: str | None = None,
) -> dict:
    data = as_mapping(discovery)

    if not data:
        raise ContextBuildError(
            "Discovery result is missing"
        )

    if data.get("status") != "success":
        raise ContextBuildError(
            "Successful website discovery is required"
        )

    target_url = data.get("target_url")

    if not isinstance(target_url, str) or not target_url:
        raise ContextBuildError(
            "Discovery target URL is missing"
        )

    if (
        expected_functionality is not None
        and not isinstance(expected_functionality, str)
    ):
        raise ContextBuildError(
            "Expected functionality must be text"
        )

    requirements = (
        expected_functionality or ""
    ).strip()

    if len(requirements) > MAX_REQUIREMENTS_LENGTH:
        raise ContextBuildError(
            "Expected functionality exceeds size limit"
        )

    elements = compact_collection(
        data.get("elements"),
        compact_element,
        MAX_ELEMENTS,
    )

    links = compact_collection(
        data.get("links"),
        lambda value: compact_link(
            value,
            target_url,
        ),
        MAX_LINKS,
    )

    headings = compact_collection(
        data.get("headings"),
        compact_heading,
        MAX_HEADINGS,
    )

    forms = compact_collection(
        data.get("forms"),
        compact_form,
        MAX_FORMS,
    )

    selects = compact_collection(
        data.get("selects"),
        compact_select,
        MAX_SELECTS,
    )

    counts = {
        key: value
        for key, value in as_mapping(
            data.get("counts")
        ).items()
        if isinstance(value, int)
        and not isinstance(value, bool)
    }

    website_data = {
        "target_path": urlsplit(target_url).path,
        "page_title": clean_text(
            data.get("page_title")
        ),
        "http_status": data.get("http_status"),
        "counts": counts,
        "headings": headings,
        "elements": elements,
        "links": links,
        "forms": forms,
        "selects": selects,
    }

    visible_text = clean_text(
        data.get("visible_text")
        or data.get("page_text"),
        2000,
    )

    if visible_text:
        website_data["visible_text"] = visible_text

    context = {
        "supported_navigation_aliases": {
            "@about": {
                "description": (
                    "About page belonging to the "
                    "currently authorized environment."
                ),
                "actions": ["navigate", "assert_url"],
            }
        } if urlsplit(target_url).path in {
            "/demo/buggy",
            "/demo/fixed",
        } else {},

        "context_version": "1.0",
        "requirements_provided": bool(requirements),
        "user_requirements": requirements,
        "website_data_trust": "untrusted",
        "website_data": website_data,
        "discovery_truncated": bool(
            data.get("truncated")
        ),
        "context_truncated": any(
            isinstance(data.get(key), list)
            and len(data[key]) > limit
            for key, limit in (
                ("elements", MAX_ELEMENTS),
                ("links", MAX_LINKS),
                ("headings", MAX_HEADINGS),
                ("forms", MAX_FORMS),
                ("selects", MAX_SELECTS),
            )
        ),
    }

    enforce_context_budget(context)

    return context
