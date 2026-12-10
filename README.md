# ShipGuard AI

**AI-powered, evidence-based automated website testing and regression verification.**

ShipGuard AI discovers website functionality, generates structured test plans using Gemini, executes tests through Playwright, analyzes observed failures and verifies fixes by reusing the original validated test plan.

## Live Deployment & Project Links

| Resource | Description | Link |
|---|---|---|
| ShipGuard AI | Live application dashboard | [Open application](https://primarily-calgary-amount-cliff.trycloudflare.com/) |
| Buggy DemoShop | Controlled defective testing environment | [Open Buggy Demo](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/buggy) |
| Fixed DemoShop | Corrected regression testing environment | [Open Fixed Demo](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/fixed) |
| Backend API | FastAPI base URL prefix | [API base](https://primarily-calgary-amount-cliff.trycloudflare.com/api) |
| Backend health check | Backend service status | [Health check](https://primarily-calgary-amount-cliff.trycloudflare.com/api/health) |
| Swagger UI | Interactive API documentation | [Swagger](https://primarily-calgary-amount-cliff.trycloudflare.com/docs) |
| ReDoc | API reference documentation | [ReDoc](https://primarily-calgary-amount-cliff.trycloudflare.com/redoc) |
| GitHub repository | Project source code | [GitHub](https://github.com/Aquib-Ashraf/shipguard-ai) |

> The live application uses a temporary Cloudflare HTTPS
> tunnel connected to the Docker deployment.
> Dashboard and sensitive API access require deployment
> credentials. Availability depends on the host remaining online.

## Features

- Automated website discovery and DOM inspection.
- AI-generated, schema-validated executable test plans.
- Deterministic browser automation using Playwright.
- Functional assertions and browser evidence collection.
- AI-assisted failure analysis with severity, reproduction steps and suggested corrections.
- SQLite-backed scan history.
- Regression testing without regenerating the original test plan.
- SHA-256 test plan integrity verification.
- Interactive dashboard for scans, reports and regression comparisons.
- Graceful handling of AI provider failures.
- Authorized testing environments and restricted browser navigation.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| Browser automation | Playwright, Chromium |
| Artificial intelligence | Google Gemini |
| Persistence | SQLite |
| Testing | pytest, pytest-asyncio |
| Version control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[React Dashboard] --> B[FastAPI]
    B --> C[Target Validation]
    C --> D[Website Discovery]
    D --> E[Gemini Test Planner]
    E --> F[Pydantic Plan Validation]
    F --> G[Playwright Test Executor]
    G --> H[Execution Evidence]
    H --> I[AI Failure Analyzer]
    I --> J[SQLite Repository]
    J --> K[Scan History]
    J --> L[Regression Service]
    L --> G
    L --> M[Regression Comparison]
    M --> A
    K --> A
```

## Local Installation

### Prerequisites

- Python 3.11
- Node.js and npm
- Git
- Gemini API key

### Clone the repository

```bash
git clone https://github.com/Aquib-Ashraf/shipguard-ai.git
cd shipguard-ai
```

### Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
python3 -m playwright install chromium

cp .env.example .env
```

Configure the Gemini API key and a supported Gemini model in `backend/.env`.

Never commit the `.env` file or real credentials.

Start the backend:

```bash
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## Demo Environments

ShipGuard AI includes two controlled e-commerce environments.

| Environment | URL |
|---|---|
| Buggy Demo | http://127.0.0.1:5173/demo/buggy |
| Fixed Demo | http://127.0.0.1:5173/demo/fixed |

The Buggy Demo contains four intentionally introduced functional defects involving authentication, search filtering, shopping cart calculation and About page availability.

The Fixed Demo implements the expected corrected behavior.

All demonstration credentials are synthetic.

## Application Workflow

1. Select an authorized website.
2. Provide optional functional requirements.
3. Discover website elements and navigation.
4. Generate a structured AI test plan.
5. Validate the plan against supported actions and security policies.
6. Execute independent browser tests.
7. Collect assertion outcomes and failure evidence.
8. Analyze confirmed assertion failures.
9. Persist the report and original validated test plan.
10. Execute regression testing against the corrected environment.
11. Compare original and current outcomes.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Backend health |
| POST | /api/discover | Website discovery |
| POST | /api/scan | Automated AI testing workflow |
| GET | /api/scans | Saved scan history |
| GET | /api/scans/{scan_id} | Individual saved report |
| POST | /api/regression | Exact-plan regression testing |

Interactive API documentation is available locally at `http://127.0.0.1:8000/docs`.

## Regression Classification

| Original outcome | Regression outcome | Classification |
|---|---|---|
| Passed | Passed | Still passing |
| Failed | Passed | Fixed |
| Passed | Failed | Regression |
| Failed | Failed | Still failing |
| Incomplete or invalid outcomes | Any applicable outcome | Unresolved |

Regression testing preserves the original test plan and stores a separate report linked to the original scan.

## Verified Development Results

### Automated testing

- 338 backend tests passed.
- 135 additional subtests passed.
- Backend test suite completed in 34.85 seconds during the recorded verification run.

### AI-assisted defect discovery

One live Buggy Demo scan generated five tests:

- Two passed.
- Three failed.
- No invalid, inconclusive or skipped tests.

The failures corresponded to incorrect password rejection, product search filtering and About page navigation.

The shopping cart defect was not detected by that generated plan.

### Regression performance

A separate saved original scan completed in approximately 38.21 seconds. Reusing its validated test plan against the Fixed Demo completed in approximately 3.85 seconds.

- Approximately 9.92 times faster workflow completion.
- Approximately 89.9% reduction in end-to-end duration.
- One previously failing test passed.
- No newly failing tests.
- One unresolved environment-specific navigation test.

These measurements describe one observed scan pair, not a general performance benchmark.

## Security and Reliability

- Authorized local demo targets only.
- Restricted browser navigation and network requests.
- Isolated browser contexts.
- Structured test plan validation.
- Shared operation locking.
- Synthetic test input restrictions.
- Pattern-based sensitive-data detection.
- Parameterized SQLite queries.
- Maximum stored report count of 200.
- Maximum serialized report payload of 5 MB.
- Explicit distinction between assertion failures and invalid tests.
- Graceful AI provider error handling.

## Known Limitations

- AI-generated tests may not detect every application defect.
- AI-generated root causes are hypotheses rather than source-code findings.
- The application does not automatically modify source code.
- Older environment-specific test plans may produce unresolved regression outcomes.
- AI provider availability affects new test generation and failure analysis.
- Pattern-based privacy protection is not comprehensive secret detection.
- Screenshot artifacts are not covered by the database report-count limit.
- The latest fresh initial-scan persistence correction requires successful live verification.
- Public production deployment and multi-user authentication are outside the current implementation.

## Running Tests

Backend:

```bash
cd backend
source .venv/bin/activate
python3 -m pytest tests -q
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

## Project Objective

ShipGuard AI demonstrates how AI reasoning, deterministic browser automation and evidence-based reporting can be combined into a practical software quality assurance workflow.

The project prioritizes reproducible test execution, transparent failure analysis and reliable regression comparisons over unsupported claims of complete automated bug detection.