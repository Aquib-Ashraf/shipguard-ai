from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BASE_DIR = Path(__file__).resolve().parents[2]


class GeminiSettings(BaseSettings):
    gemini_api_key: SecretStr = Field(
        default=SecretStr(""),
        repr=False,
    )

    gemini_model: str = Field(
        default="gemini-3.8-flash",
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9._-]+$",
    )

    gemini_timeout_ms: int = Field(
        default=60_000,
        ge=5_000,
        le=120_000,
    )

    gemini_max_output_tokens: int = Field(
        default=8192,
        ge=1024,
        le=16384,
    )

    gemini_temperature: float = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    @property
    def is_configured(self) -> bool:
        key = self.gemini_api_key.get_secret_value().strip()

        return bool(key) and key != "YOUR_ACTUAL_API_KEY"


gemini_settings = GeminiSettings()
