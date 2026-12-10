import asyncio

from fastapi import APIRouter, HTTPException, Response

from app.schemas.browser_check import BrowserCheckResponse
from app.services.browser_check import run_browser_check


router = APIRouter(tags=["Browser Diagnostics"])

browser_check_lock = asyncio.Lock()


@router.get(
    "/browser-check",
    response_model=BrowserCheckResponse,
    summary="Run Chromium browser diagnostics",
    description=(
        "Executes a controlled local HTML smoke test "
        "using headless Chromium and returns actual "
        "assertion results, execution duration, "
        "JavaScript errors and screenshot evidence."
    ),
)
async def browser_check(
    response: Response,
) -> BrowserCheckResponse:
    response.headers["Cache-Control"] = "no-store"

    if browser_check_lock.locked():
        raise HTTPException(
            status_code=429,
            detail="A browser check is already running.",
            headers={"Cache-Control": "no-store"},
        )

    async with browser_check_lock:
        return await run_browser_check()
