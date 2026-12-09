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
