from app.schemas.test_plan import (
    ActionType,
    MAX_TEST_CASES,
    MAX_TEST_STEPS,
)


SUPPORTED_ACTIONS = tuple(
    action.value for action in ActionType
)

SUPPORTED_SELECTOR_STRATEGIES = (
    "testid",
    "role",
    "label",
    "id",
    "css",
)

MIN_RECOMMENDED_TESTS = 5
MAX_RECOMMENDED_TESTS = MAX_TEST_CASES


def selector_atom_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "strategy": {
                "type": "string",
                "enum": list(
                    SUPPORTED_SELECTOR_STRATEGIES
                ),
            },
            "value": {
                "type": "string",
            },
            "name": {
                "type": "string",
            },
            "exact": {
                "type": "boolean",
            },
        },
        "required": [
            "strategy",
            "value",
        ],
    }


def selector_schema() -> dict:
    schema = selector_atom_schema()

    schema["properties"]["scope"] = (
        selector_atom_schema()
    )

    return schema


def step_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "step_id": {
                "type": "string",
            },
            "description": {
                "type": "string",
            },
            "action": {
                "type": "string",
                "enum": list(SUPPORTED_ACTIONS),
            },
            "selector": selector_schema(),
            "path": {
                "type": "string",
            },
            "value": {
                "type": "string",
            },
            "expected": {
                "anyOf": [
                    {"type": "string"},
                    {"type": "integer"},
                ],
            },
            "match": {
                "type": "string",
                "enum": [
                    "exact",
                    "contains",
                ],
            },
        },
        "required": [
            "step_id",
            "description",
            "action",
        ],
    }


def test_case_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "test_id": {
                "type": "string",
            },
            "name": {
                "type": "string",
            },
            "description": {
                "type": "string",
            },
            "expected_behavior": {
                "type": "string",
            },
            "steps": {
                "type": "array",
                "items": step_schema(),
            },
        },
        "required": [
            "test_id",
            "name",
            "description",
            "expected_behavior",
            "steps",
        ],
    }


def build_output_schema() -> dict:
    return {
        "type": "object",
        "properties": {
            "plan_id": {
                "type": "string",
            },
            "name": {
                "type": "string",
            },
            "description": {
                "type": "string",
            },
            "tests": {
                "type": "array",
                "items": test_case_schema(),
            },
        },
        "required": [
            "plan_id",
            "name",
            "description",
            "tests",
        ],
    }
