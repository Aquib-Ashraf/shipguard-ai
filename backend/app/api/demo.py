from fastapi import APIRouter, status
from fastapi.responses import HTMLResponse


router = APIRouter(
    prefix="/demo",
    tags=["DemoShop"],
)


def render_about_page(
    title: str,
    content: str,
    home_path: str,
) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >
    <title>{title} | DemoShop</title>
    <style>
        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            min-height: 100vh;
            background: #f8fafc;
            color: #0f172a;
            font-family: system-ui, sans-serif;
            line-height: 1.6;
        }}

        header {{
            background: #ffffff;
            border-bottom: 1px solid #e2e8f0;
        }}

        nav {{
            max-width: 1100px;
            margin: auto;
            padding: 20px 24px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
        }}

        .brand {{
            font-size: 24px;
            font-weight: 700;
            color: #2563eb;
        }}

        a {{
            color: #2563eb;
            text-decoration: none;
        }}

        a:hover {{
            text-decoration: underline;
        }}

        main {{
            max-width: 760px;
            margin: 60px auto;
            padding: 0 24px;
        }}

        article {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 32px;
        }}

        h1 {{
            margin-top: 0;
            line-height: 1.3;
        }}

        p {{
            color: #475569;
        }}

        .button {{
            display: inline-block;
            margin-top: 20px;
            padding: 10px 20px;
            border-radius: 8px;
            background: #2563eb;
            color: #ffffff;
            font-weight: 500;
        }}

        .button:hover {{
            background: #1d4ed8;
            text-decoration: none;
        }}

        footer {{
            text-align: center;
            color: #64748b;
            padding: 24px;
            font-size: 14px;
        }}
    </style>
</head>

<body>
    <header>
        <nav aria-label="Main navigation">
            <a class="brand" href="{home_path}">
                DemoShop
            </a>

            <a href="{home_path}">
                Home
            </a>
        </nav>
    </header>

    <main>
        <article>
            <h1>{title}</h1>

            {content}

            <a
                class="button"
                href="{home_path}"
                data-testid="back-to-shop"
            >
                Back to shop
            </a>
        </article>
    </main>

    <footer>
        DemoShop — Electronics and accessories
    </footer>
</body>
</html>"""


@router.get(
    "/fixed/about",
    response_class=HTMLResponse,
    status_code=status.HTTP_200_OK,
)
async def fixed_about():
    content = """
        <p>
            Welcome to DemoShop, your destination for
            everyday electronics and accessories.
        </p>

        <p>
            Explore our collection of headphones,
            wireless mice, keyboards and smartwatches.
        </p>

        <p>
            We aim to provide a simple and convenient
            shopping experience.
        </p>
    """

    return HTMLResponse(
        content=render_about_page(
            title="About DemoShop",
            content=content,
            home_path="/demo/fixed",
        ),
        status_code=status.HTTP_200_OK,
        headers={"Cache-Control": "no-store"},
    )


@router.get(
    "/buggy/about",
    response_class=HTMLResponse,
    status_code=status.HTTP_404_NOT_FOUND,
)
async def buggy_about():
    content = """
        <p>
            The page you are looking for could not
            be found.
        </p>

        <p>
            Please return to the shop to continue browsing.
        </p>
    """

    return HTMLResponse(
        content=render_about_page(
            title="404 — Page not found",
            content=content,
            home_path="/demo/buggy",
        ),
        status_code=status.HTTP_404_NOT_FOUND,
        headers={"Cache-Control": "no-store"},
    )
