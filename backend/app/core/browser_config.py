import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
SCREENSHOT_DIR = Path(
    os.environ.get(
        "SHIPGUARD_SCREENSHOT_DIR",
        str(BACKEND_DIR / "artifacts" / "screenshots"),
    )
)


class BrowserSettings(BaseSettings):
    browser_viewport_width: int = Field(
        default=1280, ge=320, le=3840
    )
    browser_viewport_height: int = Field(
        default=720, ge=240, le=2160
    )
    browser_navigation_timeout_ms: int = Field(
        default=30000, gt=0, le=120000
    )
    browser_action_timeout_ms: int = Field(
        default=10000, gt=0, le=60000
    )
    browser_launch_timeout_ms: int = Field(
        default=30000, gt=0, le=120000
    )

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


browser_settings = BrowserSettings()
