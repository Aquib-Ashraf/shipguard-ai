import os

from dataclasses import dataclass


def read_timeout(
    name: str,
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    raw_value = os.getenv(name, str(default))

    try:
        value = int(raw_value)

    except ValueError:
        raise ValueError(
            f"{name} must be an integer"
        ) from None

    if not minimum <= value <= maximum:
        raise ValueError(
            f"{name} must be between "
            f"{minimum} and {maximum}"
        )

    return value


@dataclass(frozen=True)
class TestingConfig:
    action_timeout_ms: int
    navigation_timeout_ms: int
    assertion_timeout_ms: int
    screenshot_timeout_ms: int
    test_timeout_ms: int
    suite_timeout_ms: int


def load_testing_config() -> TestingConfig:
    config = TestingConfig(
        action_timeout_ms=read_timeout(
            "TEST_ACTION_TIMEOUT_MS",
            5000,
            500,
            30000,
        ),

        navigation_timeout_ms=read_timeout(
            "TEST_NAVIGATION_TIMEOUT_MS",
            15000,
            1000,
            60000,
        ),

        assertion_timeout_ms=read_timeout(
            "TEST_ASSERTION_TIMEOUT_MS",
            5000,
            500,
            30000,
        ),

        screenshot_timeout_ms=read_timeout(
            "TEST_SCREENSHOT_TIMEOUT_MS",
            5000,
            500,
            15000,
        ),

        test_timeout_ms=read_timeout(
            "TEST_CASE_TIMEOUT_MS",
            45000,
            5000,
            120000,
        ),

        suite_timeout_ms=read_timeout(
            "TEST_SUITE_TIMEOUT_MS",
            300000,
            10000,
            600000,
        ),
    )

    if config.test_timeout_ms > config.suite_timeout_ms:
        raise ValueError(
            "Test timeout cannot exceed suite timeout"
        )

    return config


testing_config = load_testing_config()
