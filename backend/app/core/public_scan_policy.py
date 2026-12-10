from app.services.targets.registry import JUDGEDESK_URL

DEMO_REQUIREMENTS = """
Verify the following functionality:

1. Valid credentials must allow login.
2. Incorrect passwords must be rejected.
3. Product search must return only matching products.
4. Shopping cart quantities and totals must be calculated correctly.
5. The About page must load successfully.

Demo credentials:
Email: demo@example.com
Password: Demo123!
""".strip()

JUDGEDESK_REQUIREMENTS = """
Test the JudgeDesk homepage and room-entry form.

1. The homepage must load successfully.
2. Room Id and Your Name must be editable.
3. Join Room must be disabled when either field is empty.
4. Create ID must generate a non-empty room identifier.
5. Join Room must become enabled when both fields are populated.
6. Clearing either field must disable Join Room.
7. Entered synthetic values must be retained correctly.

Use only authorized synthetic test inputs.
Do not click Join Room.
Do not create or join collaboration sessions.
Do not test video, chat or room collaboration.
""".strip()


def get_public_requirements(target_url: str) -> str:
    if target_url == JUDGEDESK_URL:
        return JUDGEDESK_REQUIREMENTS

    return DEMO_REQUIREMENTS
