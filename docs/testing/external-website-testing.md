# Authorized External Website Testing

## Overview

ShipGuard AI supports functional testing of explicitly
authorized external websites in addition to its built-in
DemoShop environments.

JudgeDesk is the first integrated external application.

Target: https://judgedesk.onrender.com/

## Architecture

1. Authorized target registry
2. Target-specific network policy
3. Secure HTTPS fetching
4. Website discovery and selector extraction
5. Gemini-powered test generation
6. Test plan validation
7. Deterministic Playwright execution
8. Failure evidence collection
9. Report persistence and regression comparison

## Supported Browser Actions

- navigate
- click
- fill
- assert_visible
- assert_hidden
- assert_text
- assert_count
- assert_value
- assert_url
- assert_http_status
- assert_enabled
- assert_disabled
- assert_editable
- assert_not_empty

## Security Controls

- External targets are disabled by default.
- External websites require explicit authorization.
- Network requests are restricted by target-specific policies.
- HTTPS certificate verification is enforced.
- Private and reserved network destinations are restricted.
- Redirects are blocked by the external fetcher.
- External testing uses synthetic input values.
- JudgeDesk room joining is outside the testing scope.

## Verified Results

| Validation | Result |
|---|---|
| Backend automated tests | 369 passed |
| Backend subtests | 135 passed |
| JudgeDesk deterministic tests | 10/10 passed |
| JudgeDesk AI-generated tests | 7/7 passed |
| Supported browser actions | 14 |
| Live website discovery | Successful |

## Local Development

Start the backend:

    cd backend
    source .venv/bin/activate

    ENABLE_EXTERNAL_TARGETS=true \
    GEMINI_MODEL=gemini-3.6-flash \
    GEMINI_TIMEOUT_MS=120000 \
    python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Start the frontend in a separate terminal:

    cd frontend
    VITE_ENABLE_EXTERNAL_TARGETS=true npm run dev

Open http://127.0.0.1:5173 and select Use JudgeDesk.

## Reproducing Live Tests

From the backend directory:

    ENABLE_EXTERNAL_TARGETS=true \
    python3 -m scripts.test_judgedesk_live

    ENABLE_EXTERNAL_TARGETS=true \
    GEMINI_MODEL=gemini-3.6-flash \
    GEMINI_TIMEOUT_MS=120000 \
    python3 -m scripts.test_judgedesk_ai

## Current Limitations

- Only explicitly registered websites are supported.
- JudgeDesk testing covers its homepage and room-entry form.
- Room joining, collaborative coding, video and live chat
  are outside the current testing scope.
- AI test generation depends on Gemini availability.
- Passing tests do not establish that an application is
  entirely defect-free.
- Dashboard persistence, external regression and production
  isolation require final release verification.
