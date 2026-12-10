# ShipGuard AI

ShipGuard AI is an AI-assisted website testing platform
designed to help developers identify functional issues
before shipping web applications.

The planned system combines AI-generated test cases,
deterministic browser automation and evidence-based
test reports.

## Current Development Status

Phase 1: Project initialization and frontend/backend
connectivity.

### Implemented Features

- Modular FastAPI backend
- Environment-based backend configuration
- REST API health endpoint
- Automatically generated Swagger API documentation
- React frontend powered by Vite
- Tailwind CSS styling
- Responsive dark-themed landing page
- Website URL and expected functionality inputs
- Real-time backend connectivity indicator
- Automatic backend disconnection and recovery detection
- Environment-based frontend API configuration

The Start Scan button remains disabled until the
testing engine is implemented.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React |
| Build Tool | Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| ASGI Server | Uvicorn |
| Configuration | Pydantic Settings |
| API Communication | REST, Fetch API |
| Version Control | Git and GitHub |

## Project Structure

    shipguard-ai/
    ├── backend/
    │   ├── app/
    │   │   ├── api/
    │   │   │   └── health.py
    │   │   ├── core/
    │   │   │   └── config.py
    │   │   └── main.py
    │   ├── .env.example
    │   └── requirements.txt
    ├── frontend/
    │   ├── src/
    │   │   ├── components/
    │   │   ├── hooks/
    │   │   ├── pages/
    │   │   ├── services/
    │   │   ├── App.jsx
    │   │   ├── index.css
    │   │   └── main.jsx
    │   ├── .env.example
    │   ├── package.json
    │   ├── package-lock.json
    │   └── vite.config.js
    ├── .gitignore
    └── README.md

## Local Development Setup

### Prerequisites

- Git
- Python 3.11 or compatible
- Node.js 22.12+ within the Node.js 22 release line
- npm
- VS Code (recommended)

### Clone the Repository

GitHub repository access is required while the
repository remains private.

    git clone https://github.com/Aquib-Ashraf/shipguard-ai.git
    cd shipguard-ai

### Backend Setup

From the project root:

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp -n .env.example .env

Start the backend:

    python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

Backend URLs:

- API: http://127.0.0.1:8000
- Health endpoint: http://127.0.0.1:8000/api/health
- Swagger documentation: http://127.0.0.1:8000/docs
- OpenAPI specification: http://127.0.0.1:8000/openapi.json

### Frontend Setup

Open a separate terminal from the project root:

    cd frontend
    npm ci
    cp -n .env.example .env

Start the frontend:

    npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

Open http://127.0.0.1:5173 in a browser.

Both servers must be running for full frontend/backend
connectivity.

## API Reference

### GET /api/health

Returns the current backend service status, version
and configured environment.

Example response:

    {
      "status": "ok",
      "service": "ShipGuard AI",
      "version": "0.1.0",
      "environment": "development"
    }

The frontend uses this endpoint to determine actual
backend availability.

## Environment Configuration

Backend configuration is managed through environment
variables using the provided .env.example template.

The frontend uses VITE_API_BASE_URL to configure the
backend API address.

Local default:

    VITE_API_BASE_URL=http://127.0.0.1:8000

Frontend environment variables are exposed to the
browser and must never contain secrets.

## Connectivity Architecture

The frontend separates connectivity into three layers:

- API service: HTTP requests and response validation.
- React hook: connectivity state and periodic checks.
- UI component: loading, connected and disconnected
  states.

The health check uses a five-second request timeout
and a ten-second delay between completed checks.

No connectivity results are simulated.

## Development Verification

Backend dependency verification:

    cd backend
    source .venv/bin/activate
    python -m pip check

Backend health verification:

    curl -i http://127.0.0.1:8000/api/health

Frontend lint and production build:

    cd frontend
    npm run lint
    npm run build

## Security and Version Control

The repository excludes:

- Local environment files and credentials
- Python virtual environments
- Python bytecode and caches
- Node.js dependencies
- Generated frontend builds
- Local databases
- Generated testing artifacts

Environment templates and dependency lock files
are retained in version control.

Secrets must never be committed to the repository.

## Planned Features

The following features are not implemented yet:

- AI-generated test plans
- Playwright browser automation
- Test execution engine
- Screenshot and failure evidence collection
- Persistent scan history
- Structured test reports
- DemoShop testing environment
- Production deployment

## Development Approach

ShipGuard AI is developed incrementally with modular
implementation, verification at each milestone and
meaningful Git commits.

Test results will be generated from actual execution,
not fabricated or simulated analytics.

---

## Browser Automation - Phase 2

ShipGuard AI uses Python Playwright and headless Chromium
to perform real browser automation using a controlled
local HTML document.

### Browser Setup

From the project root:

```bash
cd backend
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Verify the installation:

```bash
python -m playwright --version
python -m playwright install --list
python -m pip check
```

For supported Linux deployment environments:

```bash
python -m playwright install --with-deps chromium
```

Browser binaries must be installed separately from Python
dependencies and are not committed to Git.

### Browser Service

The reusable browser automation service supports:

- Asynchronous Playwright operations.
- Headless Chromium execution.
- Isolated browser contexts.
- Configurable viewport and timeouts.
- Screenshot capture with unique filenames.
- JavaScript runtime error collection.
- Exception handling and resource cleanup.

Browser configuration is defined in
`backend/app/core/browser_config.py`.

Available environment settings are documented in
`backend/.env.example`.

### Browser Diagnostics Workflow

1. Launch headless Chromium.
2. Create an isolated browser context.
3. Render the controlled HTML fixture.
4. Read the actual page title and heading.
5. Verify the initial result message.
6. Fill the text input.
7. Click the interaction button.
8. Verify the updated result message.
9. Capture screenshot evidence.
10. Collect JavaScript runtime errors.
11. Close the browser and context.
12. Return structured execution results.

### API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /api/health | Backend health |
| GET | /api/browser-check | Execute browser diagnostics |
| GET | /artifacts/screenshots/{filename} | Screenshot evidence |
| GET | /docs | Interactive API documentation |

Run browser diagnostics directly:

```bash
curl http://127.0.0.1:8000/api/browser-check
```

The response includes actual assertion results,
browser information, execution duration, screenshot
URL, JavaScript errors and execution error details.

Execution statuses:

- `passed`: All assertions passed without JavaScript errors.
- `failed`: An assertion failed or a JavaScript error occurred.
- `error`: A browser or infrastructure operation failed.

The endpoint does not accept arbitrary external URLs.

### Frontend Browser Diagnostics

Start the frontend and backend using the existing
development instructions.

Open http://127.0.0.1:5173 and select Run Browser Check.

The interface displays actual execution results,
assertion outcomes, duration, browser information,
JavaScript errors and screenshot evidence.

Loading, failure and network error states are supported.

The main Start Scan button remains disabled until
the testing engine is implemented.

### Screenshot Artifacts

Screenshots are stored in:

```text
backend/artifacts/screenshots/
```

Each screenshot uses a unique filename.

FastAPI exposes only the dedicated screenshot directory
through the `/artifacts/screenshots` static route.

Generated screenshots are excluded from Git.

Screenshot URLs are not authenticated. Only controlled
diagnostic evidence should be stored in this directory.

### Automated Testing

From the project root:

```bash
cd backend
source .venv/bin/activate
python -m unittest discover -s tests -v
```

The automated test suite covers:

- Successful browser execution.
- Incorrect webpage behavior detection.
- JavaScript runtime error collection.
- Missing HTML fixture handling.
- Simulated browser launch failure.
- Repeated browser execution.
- Browser cleanup after success.
- Browser cleanup after failure.
- Browser context isolation.

Frontend quality checks from the project root:

```bash
npm --prefix frontend run lint
npm --prefix frontend run build
```

### Browser Automation Architecture

```text
React BrowserDiagnostics
          |
          v
    Browser API Client
          |
          v
    FastAPI API Router
          |
          v
    Browser Smoke Test
          |
          v
  Reusable Browser Service
          |
          v
  Playwright + Chromium
          |
          v
 Assertions + Screenshots
```

### Current Limitations

- Diagnostics use a controlled local HTML fixture.
- Each execution launches a fresh Chromium browser.
- Browser contexts are isolated between executions.
- Concurrency protection is limited to one backend process.
- Screenshot artifacts are stored locally.
- Automatic artifact retention is not implemented.
- Public deployment requires additional access controls.
- Arbitrary external website testing is not enabled.
- AI integration is not implemented.
- DemoShop is not implemented.
- The complete testing engine is not implemented.
