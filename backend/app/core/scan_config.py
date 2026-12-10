from pathlib import Path

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BASE_DIR = Path(__file__).resolve().parents[2]


class ScanSettings(BaseSettings):

    scan_timeout_ms: int = Field(
        default=660_000,
        ge=30_000,
        le=1_200_000,
    )

    scan_retry_after_seconds: int = Field(
        default=5,
        ge=1,
        le=60,
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )


scan_settings = ScanSettings()
