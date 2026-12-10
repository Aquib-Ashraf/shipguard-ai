from app.services.targets.registry import (
    get_target_profile,
)
from app.services.testing.errors import InvalidTestError


SYNTHETIC_INPUTS = frozenset({
    "",
    "ShipGuard Tester",
    "shipguard-test-room",
})


def validate_external_step(target_url, step):
    profile = get_target_profile(target_url)

    if profile is None:
        raise InvalidTestError(
            "unauthorized_target",
            "Target profile unavailable.",
        )

    if not profile.external:
        return

    if step.action == "navigate":
        if step.path not in {".", "/"}:
            reject()
        return

    if step.action.startswith("assert_"):
        return

    selector = getattr(step, "selector", None)

    if selector is None or selector.scope is not None:
        reject()

    if step.action == "click":
        if (
            selector.strategy == "role"
            and selector.value == "button"
            and selector.name == "Create ID"
            and selector.exact is True
        ):
            return

        reject()

    if step.action == "fill":
        allowed_selectors = set()

        for placeholder in ("Room Id", "Your Name"):
            allowed_selectors.add(
                f'input[placeholder="{placeholder}"]'
            )

            escaped = "".join(
                chr(92) + format(ord(char), "x") + " "
                for char in placeholder
            )

            allowed_selectors.add(
                f'input[placeholder="{escaped}"]'
            )

        if (
            selector.strategy == "css"
            and selector.value in allowed_selectors
            and step.value in SYNTHETIC_INPUTS
        ):
            return

        reject()

    reject()


def reject():
    raise InvalidTestError(
        "external_action_not_authorized",
        "The action is outside the authorized testing scope.",
    )
