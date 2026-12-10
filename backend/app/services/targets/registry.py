import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from app.core.discovery_config import discovery_settings


JUDGEDESK_URL = "https://judgedesk.onrender.com/"


@dataclass(frozen=True)
class TargetProfile:
    target_id: str
    name: str
    origin: str
    entry_path: str
    readiness_selector: str
    environment: str
    external: bool = False

    @property
    def url(self) -> str:
        return self.origin + self.entry_path


def external_targets_enabled() -> bool:
    return (
        os.getenv("ENABLE_EXTERNAL_TARGETS", "false")
        .strip()
        .lower()
        == "true"
    )


def get_authorized_targets() -> tuple[TargetProfile, ...]:
    targets = []

    for origin in sorted(discovery_settings.allowed_origins):
        for version in ("buggy", "fixed"):
            targets.append(
                TargetProfile(
                    target_id=f"demoshop-{version}",
                    name=f"DemoShop ({version})",
                    origin=origin,
                    entry_path=f"/demo/{version}",
                    readiness_selector='[data-testid="demo-shop"]',
                    environment=version,
                )
            )

    if external_targets_enabled():
        targets.append(
            TargetProfile(
                target_id="judgedesk",
                name="JudgeDesk",
                origin="https://judgedesk.onrender.com",
                entry_path="/",
                readiness_selector='input[placeholder="Room Id"]',
                environment="external",
                external=True,
            )
        )

    return tuple(targets)


def get_target_profile(url: str) -> TargetProfile | None:
    if not isinstance(url, str):
        return None

    return next(
        (
            target
            for target in get_authorized_targets()
            if target.url == url
        ),
        None,
    )


def get_target_origin(url: str) -> str:
    parsed = urlsplit(url)
    return f"{parsed.scheme}://{parsed.netloc}"
