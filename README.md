# ShipGuard AI

**AI-powered automated website testing, failure analysis and regression verification.**

ShipGuard AI combines AI-generated functional test plans with deterministic browser automation to help developers discover, understand and verify website defects using observable execution evidence.

## Live Deployment & Project Links

| Resource | Description | Link |
|---|---|---|
| ShipGuard AI | Live application dashboard | [Launch Application](https://primarily-calgary-amount-cliff.trycloudflare.com/) |
| Buggy DemoShop | E-commerce environment containing controlled defects | [Open Buggy Demo](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/buggy) |
| Fixed DemoShop | Corrected environment for regression testing | [Open Fixed Demo](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/fixed) |
| Backend API | FastAPI base URL prefix | [API Base](https://primarily-calgary-amount-cliff.trycloudflare.com/api) |
| Backend Health Check | Backend connectivity and service status | [Health Check](https://primarily-calgary-amount-cliff.trycloudflare.com/api/health) |
| Swagger UI | Interactive API documentation | [Swagger Documentation](https://primarily-calgary-amount-cliff.trycloudflare.com/docs) |
| ReDoc | Alternative API reference | [ReDoc Documentation](https://primarily-calgary-amount-cliff.trycloudflare.com/redoc) |
| GitHub Repository | Project source code and development history | [View Repository](https://github.com/Aquib-Ashraf/shipguard-ai) |

> The live application is publicly accessible without authentication through a Cloudflare HTTPS tunnel. Website testing is restricted to authorized DemoShop environments, and resource-intensive operations are rate-limited. Availability depends on the host computer remaining online.
>
> The tunnel URL is temporary and may change after a restart. The API base is a route prefix rather than a standalone endpoint.

## Project Overview

Traditional functional testing requires developers to manually identify website functionality, write test cases, execute browser interactions and investigate failures. This process can become repetitive and time-consuming.

ShipGuard AI automates significant portions of this workflow by combining website discovery, AI-assisted test generation, deterministic browser execution and evidence-based failure analysis.

Gemini generates structured test plans based on discovered website elements and supplied functional requirements. Pydantic validates the generated plans before Playwright executes them in isolated browser contexts.

Test outcomes are determined by actual browser assertions rather than AI predictions. When assertions fail, ShipGuard AI collects execution evidence and uses AI to explain observed failures, suggest possible root causes and recommend corrective actions.

The original validated test plan can subsequently be reused against a corrected environment to verify fixes and identify regressions.

## Key Features

| Feature | Description |
|---|---|
| Automated Website Discovery | Extracts website elements, forms, links, headings and relevant browser context. |
| AI Test Generation | Generates structured functional test cases using Google Gemini. |
| Test Plan Validation | Validates generated actions, selectors, navigation targets and assertions using Pydantic. |
| Deterministic Execution | Executes functional tests through Playwright and Chromium. |
| Failure Evidence | Captures screenshots, expected and actual values, JavaScript errors and network failures where available. |
| AI Failure Analysis | Explains confirmed assertion failures using collected evidence. |
| Suggested Fixes | Provides possible root causes, corrective recommendations and reproduction steps. |
| Regression Testing | Reuses the original validated test plan without additional AI test generation. |
| Plan Integrity | Uses SHA-256 hashing to verify test plan consistency. |
| Scan History | Stores and retrieves completed reports using SQLite. |
| Interactive Dashboard | Displays scan results, failure details, evidence and regression comparisons. |
| Controlled Demo Environments | Provides buggy and corrected versions of a simulated e-commerce website. |
| Containerized Deployment | Packages the frontend, backend and browser runtime into a Docker container. |

## System Architecture

```mermaid
flowchart TD
    subgraph Frontend["Frontend - React, Vite, Tailwind CSS"]
        A["Website URL and Functional Requirements"]
        B["Scan Dashboard"]
        C["Report and Scan History"]
        D["Regression Comparison"]
    end

    subgraph Backend["Backend - FastAPI"]
        E["Target and Request Validation"]
        F["Website Discovery"]
        G["AI Test Planner"]
        H["Pydantic Test Plan Validation"]
        I["Playwright Test Execution"]
        J["Execution Evidence"]
        K["Failure Analysis"]
        L["Test Report"]
        M["Regression Service"]
        N["Outcome Comparison"]
    end

    subgraph AI["AI Integration"]
        O["Google Gemini"]
    end

    subgraph Persistence["Persistence"]
        P[("SQLite Database")]
        Q["Screenshot Artifacts"]
    end

    A --> B
    B --> E
    E --> F
    F --> G
    G <--> O
    G --> H
    H --> I
    I --> J
    J --> K
    K <--> O
    K --> L
    J --> Q
    L --> P
    P --> C
    L --> C
    C --> M
    P -->|"Original validated test plan"| M
    M --> I
    I --> N
    P -->|"Original outcomes"| N
    N --> D
    N -->|"Regression report"| P
```

### Deployment Architecture

```mermaid
flowchart LR
    A["User Browser"] --> B["Cloudflare HTTPS Tunnel"]

    subgraph Host["Host Computer"]
        subgraph Docker["Docker Container"]
            C["FastAPI"]
            D["React Production Build"]
            E["Playwright Chromium"]
            F["DemoShop Environments"]
        end

        G[("Persistent SQLite Volume")]
        H["Persistent Screenshot Volume"]
    end

    B --> C
    C --> D
    C --> E
    E --> F
    C --> G
    E --> H
    C <-->|"AI Requests"| I["Google Gemini API"]
```

### Application Workflow

1. The user selects an authorized website and optionally provides functional requirements.
2. The discovery engine collects relevant website information.
3. Gemini generates a structured functional test plan.
4. Pydantic validates the generated plan.
5. Playwright executes the validated tests in isolated browser contexts.
6. Assertion outcomes and available failure evidence are collected.
7. Gemini analyzes confirmed assertion failures.
8. The application generates a report and attempts to persist it.
9. Regression testing retrieves and reuses the original validated plan.
10. Original and regression outcomes are compared and displayed.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 |
| Frontend Build Tool | Vite |
| Styling | Tailwind CSS |
| Backend | Python 3.11, FastAPI |
| ASGI Server | Uvicorn |
| Schema Validation | Pydantic |
| Browser Automation | Playwright |
| Browser Engine | Chromium |
| Artificial Intelligence | Google Gemini |
| Demonstrated Gemini Model | gemini-3.6-flash |
| Database | SQLite |
| Backend Testing | pytest |
| Frontend Code Quality | ESLint |
| Containerization | Docker, Docker Compose |
| Public HTTPS Access | Cloudflare Quick Tunnel |
| Version Control | Git, GitHub |

The Gemini model is configurable through environment variables and depends on provider availability.

## Quick Demonstration

### Step 1: Open ShipGuard AI

Visit the [live application](https://primarily-calgary-amount-cliff.trycloudflare.com/).

### Step 2: Select Buggy DemoShop

Choose the **Buggy Demo** option in the scan interface.

The application automatically selects the configured internal testing target.

### Step 3: Enter Functional Requirements

Copy the following requirements into the functional requirements field:

```text
Verify the following e-commerce functionality:

1. Valid login using demo@example.com and Demo123!
   must succeed.

2. Login using WrongPassword123! must be rejected.

3. Searching for headphones must return only the
   Headphones product.

4. Headphones cost ₹500 each. Adding one and
   increasing its quantity to two must update the
   item subtotal and cart total to ₹1000.

5. The About page must return HTTP 200.

Use observable browser evidence and meaningful
assertions to verify each requirement.

Use only synthetic demo inputs and discovered
selectors.
```

### Step 4: Start the Scan

Click **Start Scan**.

ShipGuard AI performs website discovery, generates a validated test plan and executes the tests using Playwright.

### Step 5: Review the Test Report

Inspect the available report information:

- Generated functional test cases.
- Passed and failed assertions.
- Invalid, skipped or inconclusive tests.
- Expected and actual behavior.
- Screenshot evidence.
- JavaScript and network errors.
- AI-generated failure explanations.
- Possible root causes.
- Suggested corrective actions.
- Reproduction steps.

### Step 6: Run Regression Testing

If the original report was successfully saved, select the **Fixed Demo** regression target.

Start regression testing to execute the original validated test plan against the corrected environment.

### Step 7: Compare Results

Review the original and regression outcomes, including fixed failures, newly failing tests, remaining failures and unresolved results.

## DemoShop Testing Environment

ShipGuard AI includes two controlled versions of a simulated e-commerce application.

| Environment | Purpose |
|---|---|
| [Buggy DemoShop](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/buggy) | Contains four intentionally introduced functional defects. |
| [Fixed DemoShop](https://primarily-calgary-amount-cliff.trycloudflare.com/demo/fixed) | Implements the expected corrected behavior. |

Both environments provide comparable interfaces and selectors to support reproducible functional and regression testing.

### Simulated Login Credentials

| Field | Value |
|---|---|
| Email | demo@example.com |
| Password | Demo123! |
| Invalid password for testing | WrongPassword123! |

These credentials are synthetic and are intended only for the controlled demonstration environment.

### Intentionally Seeded Defects

| Defect | Buggy Behavior | Expected Fixed Behavior |
|---|---|---|
| Authentication | Incorrect passwords may be accepted. | Incorrect passwords are rejected. |
| Product Search | Searching for headphones returns incorrect results. | Only matching products are returned. |
| Cart Calculation | Cart total does not correctly reflect quantity changes. | Subtotal and cart total reflect product price multiplied by quantity. |
| About Page | The About endpoint returns HTTP 404. | The About endpoint returns HTTP 200. |

These are known defects intentionally introduced into the demonstration environment. They are not automatically counted as AI-detected defects.

Actual detected failures depend on the generated test plan, assertion quality and observed execution results.

## Regression Testing

ShipGuard AI performs regression testing by retrieving the original validated test plan from SQLite and executing it against an authorized target.

The regression workflow does not regenerate the test plan using Gemini.

### Outcome Classification

| Original Outcome | Regression Outcome | Classification |
|---|---|---|
| Failed | Passed | Fixed |
| Failed | Failed | Still Failing |
| Passed | Failed | Regression |
| Passed | Passed | Still Passing |
| Any incomplete or invalid outcome | Any applicable outcome | Unresolved |

The original report is preserved, and the regression report is stored separately with a reference to its parent scan.

Test plan hashes provide an integrity check to confirm that the original validated plan is reused.

## Project Directory Structure

```text
shipguard-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── ai/
│   │   │   ├── analysis/
│   │   │   ├── discovery/
│   │   │   ├── persistence/
│   │   │   ├── regression/
│   │   │   ├── scan/
│   │   │   └── testing/
│   │   └── main.py
│   ├── scripts/
│   ├── tests/
│   ├── storage/
│   ├── artifacts/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── .env.example
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
├── docs/
├── .dockerignore
├── .gitignore
├── Dockerfile
├── compose.yaml
└── README.md
```

The storage and artifact directories are generated at runtime and excluded from version control.

## Local Development Setup

### Prerequisites

- Python 3.11
- Node.js 22.12 or newer within the supported Node.js 22 release line
- npm
- Git
- Google Gemini API key
- Docker Desktop, optional for containerized execution

### 1. Clone the Repository

```bash
git clone https://github.com/Aquib-Ashraf/shipguard-ai.git

cd shipguard-ai
```

Repository access is required if the GitHub repository is private.

### 2. Configure the Backend

```bash
cd backend

python3 -m venv .venv

source .venv/bin/activate

python3 -m pip install --upgrade pip

pip install -r requirements.txt

python3 -m playwright install chromium
```

On Linux, additional browser system dependencies may be required:

```bash
python3 -m playwright install --with-deps chromium
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Configure the following values in `backend/.env`:

```dotenv
ENVIRONMENT=development

GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.6-flash
GEMINI_TIMEOUT_MS=120000

DISCOVERY_ALLOWED_ORIGINS=http://127.0.0.1:5173,http://127.0.0.1:4173
```

Set `GEMINI_API_KEY` privately using a valid API key from [Google AI Studio](https://aistudio.google.com/apikey).

Use a Gemini model available to your API account.

Never commit actual API keys, environment files, private credentials or generated databases.

### 4. Start the Backend

```bash
python3 -m uvicorn app.main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

Local backend resources:

| Resource | URL |
|---|---|
| Backend | http://127.0.0.1:8000 |
| Health Check | http://127.0.0.1:8000/api/health |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

### 5. Configure the Frontend

Open a separate terminal from the project root:

```bash
cd frontend

npm ci

cp .env.example .env
```

Configure `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 6. Start the Frontend

```bash
npm run dev
```

Open the application at:

http://127.0.0.1:5173

Local DemoShop environments:

- http://127.0.0.1:5173/demo/buggy
- http://127.0.0.1:5173/demo/fixed

## Docker Deployment

ShipGuard AI uses a multi-stage Docker build to package the React production frontend, FastAPI backend, Playwright and Chromium into a single runtime container.

The application runs as a non-root container user.

### Build and Start

From the project root, ensure `backend/.env` is configured, then run:

```bash
docker compose build

docker compose up -d
```

Verify the container:

```bash
docker compose ps

docker compose logs --tail=60 shipguard
```

Open:

http://127.0.0.1:8080

The container uses port 8000 internally and maps port 8080 to the host computer.

### Persistent Storage

Docker named volumes preserve SQLite reports and screenshot artifacts across container restarts.

### Public HTTPS Deployment

Cloudflare Quick Tunnel provides public HTTPS access to the locally running Docker application.

```bash
docker run --rm --name shipguard-tunnel \
  cloudflare/cloudflared:latest \
  tunnel --no-autoupdate \
  --url http://host.docker.internal:8080
```

The generated public HTTPS URL is displayed in the terminal.

The Docker container, tunnel and host computer must remain running for the public application to remain accessible.

### Stop the Application

```bash
docker compose down
```

Avoid running `docker compose down -v` unless you intend to delete the persistent application data.

## Important API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Backend health and environment information. |
| POST | /api/discover | Discover authorized website functionality. |
| POST | /api/scan | Run the complete AI-assisted testing workflow. |
| GET | /api/scans | Retrieve saved scan history. |
| GET | /api/scans/{scan_id} | Retrieve an individual saved report. |
| POST | /api/regression | Execute the original test plan against an authorized target. |
| GET | /api/demo/buggy/about | Controlled buggy About endpoint. |
| GET | /api/demo/fixed/about | Corrected About endpoint. |

Standalone discovery and developer diagnostic endpoints are restricted in production.

### API Documentation

- [Swagger UI](https://primarily-calgary-amount-cliff.trycloudflare.com/docs)
- [ReDoc](https://primarily-calgary-amount-cliff.trycloudflare.com/redoc)

### Example Scan Request

```json
{
  "url": "http://127.0.0.1:8000/demo/buggy",
  "requirements": "Verify that incorrect passwords are rejected and searching for headphones returns only matching products."
}
```

The example target is the authorized internal Docker testing address, not the public dashboard URL.

### Example Regression Request

```json
{
  "original_scan_id": "<saved-scan-id>",
  "url": "http://127.0.0.1:8000/demo/fixed"
}
```

Use an actual saved scan identifier when making a regression request.

## Security and Reliability

ShipGuard AI implements safeguards appropriate for a controlled demonstration environment:

- Authorized DemoShop target validation.
- Restricted browser navigation and network requests.
- Blocking of unauthorized external website access.
- Isolated browser contexts for test execution.
- Structured validation of AI-generated test plans.
- Bounded test plan sizes and execution timeouts.
- Shared operation locking.
- Production operation rate limiting.
- Restricted production developer endpoints.
- Cross-origin request checks for production POST requests.
- Synthetic test input restrictions for report persistence.
- Pattern-based sensitive-data detection.
- Parameterized SQLite queries.
- Bounded database report storage.
- Server-side Gemini API credentials.
- Non-root Docker execution.
- Graceful handling of AI provider failures.

The public demonstration does not require authentication. Only synthetic demonstration data should be used because saved reports and screenshots may be publicly accessible.

## Key Architectural Decisions

### AI Generation and Deterministic Execution

AI is responsible for generating structured test plans and explaining observed failures.

Playwright assertions determine actual execution outcomes. This prevents AI-generated predictions from being treated as verified test results.

### Structured Test Plans

Pydantic validates supported actions, selectors, navigation paths and assertion structures before browser execution.

This provides a controlled interface between probabilistic AI output and deterministic execution.

### Evidence-Based Failure Analysis

Failure analysis uses observed assertion results, screenshots where available, browser errors and execution context.

Suggested root causes are hypotheses rather than verified source-code findings.

### Exact-Plan Regression Testing

Regression testing reuses the original validated plan instead of generating a new one.

This improves comparability between original and corrected environments and avoids additional AI test generation.

### SQLite Persistence

SQLite provides lightweight report storage without requiring a separate database server.

Original reports and regression reports remain independently retrievable.

### Single-Container Deployment

Serving the React production build through FastAPI simplifies deployment and reduces cross-origin configuration complexity.

## Automated Testing

### Backend

```bash
cd backend

source .venv/bin/activate

python3 -m pytest tests -q
```

The backend test suite covers areas including:

- Target validation.
- Browser network restrictions.
- Website discovery.
- Test plan schemas.
- AI response validation.
- Deterministic test execution.
- Failure analysis.
- Regression classification.
- Portable navigation.
- Sensitive-data detection.

### Frontend

```bash
cd frontend

npm run lint

npm run build
```

### Docker Health Verification

```bash
docker compose ps

curl http://127.0.0.1:8080/api/health
```

## Recorded Development Results

### Functional Defect Detection

One recorded local AI-assisted scan produced five functional tests:

| Result | Count |
|---|---:|
| Generated Tests | 5 |
| Passed | 2 |
| Failed | 3 |

The failed assertions corresponded to authentication, product search and About page defects.

The cart calculation defect was not detected by that generated plan.

This represents one observed scan, not a guaranteed defect detection rate.

### Regression Verification

One recorded original scan and exact-plan regression pair produced:

| Metric | Result |
|---|---:|
| Original AI Scan Duration | 38.21 seconds |
| Regression Duration | 3.85 seconds |
| Previously Failing Tests Fixed | 1 |
| Newly Failing Tests | 0 |
| Unresolved Tests | 1 |

The regression workflow completed approximately 89.9% faster for this particular pair.

These workflows perform different amounts of work because regression avoids AI test generation. The measurements are not a general performance benchmark.

### Backend Test Verification

A recorded backend verification run reported:

- 338 passing tests.
- 135 passing additional subtests.

These are historical development results rather than a claim about the latest repository revision.

## Current Limitations

- Website testing is restricted to authorized DemoShop environments.
- AI-generated test coverage is not exhaustive.
- Generated tests may contain incorrect assumptions.
- Failure analysis does not inspect application source code.
- Suggested fixes are recommendations rather than automatic code changes.
- Gemini availability and quotas affect new scans.
- Some reports may not be persisted if storage or privacy validation fails.
- Older environment-specific test plans may produce unresolved regression results.
- Pattern-based secret detection cannot identify every form of sensitive data.
- Screenshot storage is not bounded by the database report-count limit.
- Public operation rate limits are shared and reset when the application restarts.
- Public visitors can consume the shared operation quota.
- The application is designed for controlled demonstrations rather than multi-tenant production usage.
- Cloudflare Quick Tunnel URLs are temporary.
- Public availability depends on the host computer remaining online.
- Long-running scans may encounter tunnel or proxy request timeouts.

## Future Improvements

Potential extensions include:

- Authorized testing of additional website environments.
- Improved functional coverage and test prioritization.
- More robust semantic validation of generated assertions.
- Background execution for long-running scans.
- Real-time execution progress.
- Distributed rate limiting.
- User authentication and isolated report access.
- Continuous integration and deployment workflows.
- Automated report exports.
- Cross-browser testing.
- Persistent cloud hosting with a stable domain.

## Project Objective

ShipGuard AI demonstrates the practical integration of AI-assisted reasoning, deterministic browser automation, structured validation and evidence-based software quality assurance.

The project prioritizes reproducible execution, transparent failure analysis and reliable regression comparisons over unsupported claims of complete automated defect detection.

## Authorized External Website Testing

ShipGuard AI extends its automated functional testing
capabilities beyond the built-in DemoShop environments.

### Supported Applications

| Application | Testing scope |
|---|---|
| Buggy DemoShop | Functional defect detection |
| Fixed DemoShop | Functional testing and regression verification |
| JudgeDesk | Authorized homepage and room-entry form testing |

### Verified Engineering Results

- 369 automated backend tests passed.
- 135 subtests passed.
- 10/10 deterministic JudgeDesk tests passed.
- 7/7 AI-generated JudgeDesk tests passed.
- 14 supported browser actions.
- Secure HTTPS fetching and target-specific network policies.
- AI-generated test plans with deterministic browser execution.

External website testing is disabled by default and can
be explicitly enabled for local development.

See the [External Website Testing Guide](docs/testing/external-website-testing.md)
for architecture, configuration, reproducible tests and limitations.

## Final Release

ShipGuard AI supports three authorized testing targets:

- Buggy DemoShop
- Fixed DemoShop
- JudgeDesk

### Verified Results

- 397 backend tests passed.
- 135 subtests passed.
- All four seeded DemoShop defects detected.
- All eight Fixed DemoShop tests passed.
- All ten JudgeDesk functional tests passed.
- Regression testing confirmed all four defects resolved.
- Exact original test plan reuse verified.
- Automatic deterministic fallback during Gemini outages.
- Production Chromium sandbox and network isolation.

### Live Application

https://circles-confidential-exclusively-lounge.trycloudflare.com/

### Detailed Verification

See [Final Verification](docs/testing/final-verification.md).

The live application uses a temporary Cloudflare tunnel.
AI-generated planning depends on Gemini availability.
Deterministic fallback reports are explicitly identified.
