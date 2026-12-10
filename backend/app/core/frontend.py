from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


FRONTEND_DIR = (
    Path(__file__).resolve().parents[3]
    / "frontend"
    / "dist"
)


def mount_frontend(app: FastAPI) -> None:
    index_file = FRONTEND_DIR / "index.html"
    assets_dir = FRONTEND_DIR / "assets"

    if not index_file.is_file():
        raise RuntimeError(
            "Production frontend build is missing."
        )

    if assets_dir.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=str(assets_dir)),
            name="frontend-assets",
        )

    @app.get("/", include_in_schema=False)
    @app.get("/demo/buggy", include_in_schema=False)
    @app.get("/demo/fixed", include_in_schema=False)
    async def serve_frontend():
        return FileResponse(
            index_file,
            headers={
                "Cache-Control": "no-cache",
            },
        )

    @app.get("/favicon.ico", include_in_schema=False)
    async def serve_favicon():
        from fastapi import HTTPException

        favicon = FRONTEND_DIR / "favicon.ico"

        if not favicon.is_file():
            raise HTTPException(status_code=404)

        return FileResponse(favicon)
