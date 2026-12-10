import asyncio

import httpx

from scripts.verify_test_executor import PLAN


API = "http://127.0.0.1:8000"

ORIGIN = "http://127.0.0.1:5173"


async def verify_version(client, version):

    print(f"\nTesting {version} through the API")

    response = await client.post(
        f"{API}/api/execute-tests",
        json={
            "url": f"{ORIGIN}/demo/{version}",
            "plan": PLAN.model_dump(mode="json"),
        },
    )

    assert response.status_code == 200, (
        response.status_code
    )

    assert response.headers.get(
        "cache-control"
    ) == "no-store"

    result = response.json()

    summary = result["summary"]

    print("Execution ID:", result["execution_id"])
    print("Summary:", summary)
    print("Duration:", result["duration_ms"], "ms")

    assert result["error"] is None

    assert summary["total"] == 4

    assert summary["invalid"] == 0
    assert summary["errors"] == 0
    assert summary["inconclusive"] == 0
    assert summary["skipped"] == 0

    if version == "buggy":

        assert summary["passed"] == 2
        assert summary["failed"] == 2

    else:

        assert summary["passed"] == 4
        assert summary["failed"] == 0

    for test in result["results"]:

        print(
            test["status"],
            test["name"],
        )

        failure = test.get("failure")

        if failure:

            print("  Expected:", failure["expected"])
            print("  Actual:", failure["actual"])

            screenshot = failure["screenshot_url"]

            assert screenshot is not None

            image = await client.get(
                API + screenshot
            )

            assert image.status_code == 200

            assert image.headers[
                "content-type"
            ].startswith("image/png")

            assert image.content.startswith(
                b"\x89PNG\r\n\x1a\n"
            )

            print("  Screenshot accessible")

    print(f"PASS: {version} API execution")

    return result


async def main():

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(
            660.0,
            connect=5.0,
        )
    ) as client:

        buggy = await verify_version(
            client,
            "buggy",
        )

        fixed = await verify_version(
            client,
            "fixed",
        )

        assert (
            buggy["execution_id"]
            != fixed["execution_id"]
        )

        unauthorized = await client.post(
            f"{API}/api/execute-tests",
            json={
                "url": "https://example.com",
                "plan": PLAN.model_dump(
                    mode="json"
                ),
            },
        )

        assert unauthorized.status_code == 403

        print("PASS: Unauthorized target rejected")

        invalid = await client.post(
            f"{API}/api/execute-tests",
            json={
                "url": f"{ORIGIN}/demo/fixed",
                "plan": {},
            },
        )

        assert invalid.status_code == 422

        print("PASS: Invalid plan rejected")

        cors = await client.options(
            f"{API}/api/execute-tests",
            headers={
                "Origin": ORIGIN,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": (
                    "content-type"
                ),
            },
        )

        assert cors.status_code == 200

        assert cors.headers.get(
            "access-control-allow-origin"
        ) == ORIGIN

        print("PASS: Frontend CORS preflight")

    print(
        "\nSUCCESS: Live execution API verified"
    )


if __name__ == "__main__":
    asyncio.run(main())
