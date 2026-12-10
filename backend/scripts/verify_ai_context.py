import json
import sys
from urllib.request import Request, urlopen

from app.services.ai.context_builder import (
    MAX_CONTEXT_BYTES,
    build_discovery_context,
    context_size,
    serialize_context,
)


API_URL = "http://127.0.0.1:8000/api/discover"

TARGETS = (
    "http://127.0.0.1:5173/demo/buggy",
    "http://127.0.0.1:5173/demo/fixed",
)

REQUIREMENTS = (
    "Users should be able to browse products, "
    "search for matching products, sign in with "
    "valid credentials, manage shopping cart "
    "quantities, and navigate informational pages."
)


def discover(target_url):
    payload = json.dumps(
        {"url": target_url}
    ).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST",
    )

    with urlopen(request, timeout=90) as response:
        return json.load(response)


def verify_target(target_url):
    print("=" * 65)
    print("TARGET:", target_url)
    print("=" * 65)

    discovery = discover(target_url)

    assert discovery.get("status") == "success", (
        "Website discovery failed"
    )

    context = build_discovery_context(
        discovery,
        REQUIREMENTS,
    )

    website = context["website_data"]

    original_size = len(
        json.dumps(
            discovery,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
    )

    compact_size = context_size(context)

    selectors = [
        element["selector"]
        for element in website["elements"]
        if element.get("selector")
    ]

    verified_selectors = [
        selector
        for selector in selectors
        if selector.get("verified") is True
    ]

    print("Page title:", website["page_title"])
    print("HTTP status:", website["http_status"])
    print("Headings:", len(website["headings"]))
    print("Elements:", len(website["elements"]))
    print("Links:", len(website["links"]))
    print("Forms:", len(website["forms"]))
    print("Selectors:", len(selectors))
    print("Verified selectors:", len(verified_selectors))
    print("Original discovery bytes:", original_size)
    print("Compact context bytes:", compact_size)

    reduction = (
        (1 - compact_size / original_size) * 100
    )

    print(f"Size reduction: {reduction:.1f}%")
    print("Context truncated:", context["context_truncated"])
    print("Requirements provided:", context["requirements_provided"])

    assert website["page_title"]
    assert website["http_status"] == 200
    assert website["elements"]
    assert website["headings"]
    assert website["links"]
    assert selectors
    assert verified_selectors
    assert compact_size <= MAX_CONTEXT_BYTES
    assert context["requirements_provided"]
    assert context["website_data_trust"] == "untrusted"

    print("\nSample discovered selectors:")

    for selector in verified_selectors[:5]:
        print(
            json.dumps(
                selector,
                ensure_ascii=False,
            )
        )

    serialized = serialize_context(context)

    assert "screenshot_url" not in context
    assert "javascript_errors" not in website

    assert json.loads(serialized) == context

    print("\nPASS: Real discovery context verified")


def main():
    try:
        for target in TARGETS:
            verify_target(target)

        print("\n" + "=" * 65)
        print("SUCCESS: Both DemoShop contexts verified")
        print("SUCCESS: No Gemini API calls required")
        print("=" * 65)

        return 0

    except AssertionError as exc:
        print("ERROR: Context verification failed")
        print(str(exc))
        return 1

    except Exception as exc:
        print("ERROR: Context verification failed")
        print("Error type:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(main())
