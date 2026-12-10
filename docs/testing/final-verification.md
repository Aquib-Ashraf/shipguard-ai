# ShipGuard AI — Final Verification

## Automated Testing

- 397 backend tests passed.
- 135 subtests passed.
- Production frontend build successful.

## Functional Testing

| Target | Total | Passed | Failed |
|---|---:|---:|---:|
| Buggy DemoShop | 8 | 4 | 4 |
| Fixed DemoShop | 8 | 8 | 0 |
| JudgeDesk | 10 | 10 | 0 |

All four intentionally seeded DemoShop defects were detected
using the deterministic fallback suite.

## Regression Testing

- Four defects resolved.
- Four tests remained passing.
- Zero new regressions.
- Zero unresolved tests.
- Exact original test plan hash verified.
- Regression report successfully persisted.

## Resilient AI Planning

Gemini remains the primary test planner.
When the provider is unavailable, rate limited or times out,
production scans can use predefined test plans for authorized
targets.

Fallback reports explicitly identify their planning source.

AI-generated planning was verified previously.
The final fallback pipeline was verified using a simulated
Gemini availability failure and real browser execution.

## Production Security

- Explicit website allowlist.
- Non-root Chromium execution.
- Chromium sandbox and isolated network namespace.
- Restricted external network requests.
- Container resource limits.
- Server-controlled public testing requirements.
- Public report redaction.
- JudgeDesk production screenshots disabled.

## Known Limitations

- AI generation and AI failure analysis depend on Gemini availability.
- Fallback tests are predefined rather than dynamically generated.
- JudgeDesk testing covers the homepage and room-entry form only.
- Advanced screenshot retention is a future improvement.
- Public scan history is shared.
- Temporary Cloudflare tunnel availability depends on the host.
