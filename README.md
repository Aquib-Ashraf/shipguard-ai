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

---

## DemoShop - Phase 3

DemoShop is a lightweight e-commerce application integrated
into ShipGuard AI. It provides controlled environments for
functional browser testing and regression verification.

### Available environments

| Environment | URL |
| --- | --- |
| ShipGuard Dashboard | http://127.0.0.1:5173/ |
| DemoShop Buggy | http://127.0.0.1:5173/demo/buggy |
| DemoShop Fixed | http://127.0.0.1:5173/demo/fixed |

Both DemoShop versions share the same React components,
product catalog, visual layout and stable element selectors.

The buggy environment contains four controlled functional
defects. The fixed environment provides the corresponding
corrected behavior.

### Demo credentials

- Email: `demo@example.com`
- Password: `Demo123!`

Authentication is simulated and intended exclusively
for demonstration and functional testing.

### Product catalog

| Product | Price |
| --- | --- |
| Headphones | INR 500 |
| Wireless Mouse | INR 800 |
| Keyboard | INR 1200 |
| Smartwatch | INR 1500 |

### Supported functionality

- Simulated login and logout
- Email and password validation
- Login success and error messages
- Deterministic product catalog
- Case-insensitive product search
- Empty search results state
- Shopping cart management
- Item quantity adjustment
- Item removal
- Cart count and total calculation
- About page navigation
- Responsive desktop and mobile layouts

### Running DemoShop locally

Start the backend in one terminal:

```bash
cd backend
source .venv/bin/activate

python -m uvicorn app.main:app \
    --reload \
    --host 127.0.0.1 \
    --port 8000
```

Start the frontend in another terminal:

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open the ShipGuard dashboard and select either DemoShop
environment from the testing environments section.

### Application architecture

DemoShop uses shared React components and a version
configuration to control behavioral differences between
the two storefronts.

Application state is managed using React state.
No database, persistent authentication service or
external e-commerce service is required.

Product illustrations are available locally and do not
depend on external image services.

About page navigation uses FastAPI HTML responses.
This allows Playwright to verify actual HTTP response
statuses rather than simulated frontend error messages.

Vite proxies `/api` requests to the FastAPI backend
during local development and production preview.

### Stable browser selectors

DemoShop provides semantic HTML, accessible labels and
stable `data-testid` attributes for deterministic
browser automation.

Examples include:

- `email-input`
- `password-input`
- `login-button`
- `login-error`
- `login-success`
- `logout-button`
- `search-input`
- `product-list`
- `product-card`
- `add-headphones`
- `add-mouse`
- `add-keyboard`
- `add-smartwatch`
- `cart-count`
- `cart-item`
- `increase-quantity`
- `decrease-quantity`
- `remove-item`
- `cart-total`
- `about-link`

Repeated controls are scoped to their corresponding
product cards or cart items.

### Automated verification

With both development servers running, execute:

```bash
cd backend
source .venv/bin/activate

python scripts/verify_demoshop.py
```

The verification script covers:

- Buggy storefront behavior
- Fixed storefront behavior
- Login validation and logout
- Product catalog and search
- Shopping cart operations
- Actual HTTP navigation responses
- Browser context isolation
- Existing ShipGuard functionality

The expected result is three passing verification suites.

A passing buggy verification suite means the controlled
defects behave according to their specification. It does
not mean that the buggy storefront is defect-free.

### Production build

```bash
cd frontend

npm run lint
npm run build
```

To preview the compiled frontend:

```bash
npm run preview -- \
    --host 127.0.0.1 \
    --port 4173 \
    --strictPort
```

With the backend and preview server running:

```bash
cd backend
source .venv/bin/activate

python scripts/verify_demoshop.py \
    --base-url http://127.0.0.1:4173 \
    --api-url http://127.0.0.1:8000
```

Production deployment must preserve frontend route
handling and backend API routing.

### Development verification references

- [DemoShop verification script](backend/scripts/verify_demoshop.py)
- [Controlled defect specification](docs/testing/demoshop-defects.md)

These references are intended for development verification
only. They must remain separate from future AI test
generation and website inspection pipelines.

### Phase 3 limitations

- Authentication is simulated.
- Application state is not persisted.
- Full document navigation may reset application state.
- No real user accounts or database are implemented.
- No payment processing or order management is implemented.
- AI test generation is not implemented.
- General-purpose automated website testing is not implemented.

DemoShop is a controlled testing environment, not a
production e-commerce platform.

---

## Phase 4 — Website Discovery Engine

ShipGuard AI includes a website discovery engine that
inspects the initial rendered state of an authorized
webpage using Playwright and Chromium.

The engine converts observed DOM information into a
bounded, structured representation intended for future
AI-assisted test generation.

### Discovery workflow

1. Receive a target website URL.
2. Validate the target against the configured authorization policy.
3. Launch an isolated Chromium browser context.
4. Apply browser network restrictions.
5. Navigate to the authorized target.
6. Record the final URL and HTTP response status.
7. Extract visible content and interactive elements.
8. Generate and verify Playwright-compatible selectors.
9. Capture screenshot evidence.
10. Collect JavaScript errors and failed network requests.
11. Return structured discovery results.
12. Release browser resources.

### Discovery API

Endpoint:

    POST /api/discover

Request body:

    {
      "url": "http://127.0.0.1:5173/demo/buggy"
    }

Example request:

    curl -X POST http://127.0.0.1:8000/api/discover \
      -H "Content-Type: application/json" \
      -d '{"url":"http://127.0.0.1:5173/demo/buggy"}'

Interactive API documentation:

    http://127.0.0.1:8000/docs

### Structured discovery response

The response includes:

- Discovery status
- Target URL and final URL
- Page title and HTTP status
- Element category counts
- Headings and visible page content
- Interactive elements
- Accessible labels and element attributes
- Playwright-compatible selector metadata
- Parent element relationships
- Navigation links
- Image loading information
- Forms and select options
- JavaScript runtime errors
- Failed network requests
- Screenshot URL
- Execution duration
- Extraction truncation information
- Structured error details

The discovery response describes observed webpage
structure rather than inferred functional defects.

### Selector strategy

The discovery engine prioritizes stable selectors,
including:

- data-testid attributes
- Accessible roles and names
- Associated labels
- Unique element IDs
- CSS selectors where necessary

Selector metadata records whether a locator has been
verified against the rendered page.

Repeated elements can include scope and index information
where needed to distinguish individual controls.

### Supported discovery targets

The MVP supports explicitly authorized DemoShop
environments.

Default local targets:

    http://127.0.0.1:5173/demo/buggy
    http://127.0.0.1:5173/demo/fixed

Arbitrary external websites are not supported.

### Security design

The discovery module is designed around:

- Explicit target origin and path authorization
- Restricted browser network destinations
- Redirect and final URL validation
- Isolated browser contexts
- Bounded extraction and execution deadlines
- Browser resource cleanup
- Structured public error responses
- Exclusion of raw HTML and input values
- Treatment of extracted webpage content as untrusted data

The frontend uses explicit CORS origins and permits
the POST method required by the discovery endpoint.

CORS is not a substitute for server-side URL and
network authorization.

This MVP is intended for controlled demonstration
environments, not unrestricted public website scanning.

### Frontend usage

1. Start the FastAPI backend.
2. Start the React frontend.
3. Open http://127.0.0.1:5173.
4. Enter an authorized DemoShop URL or select a demo shortcut.
5. Click Inspect Website.
6. Review the discovered elements, HTTP status and duration.
7. Inspect screenshot evidence and browser errors.
8. Expand the structured JSON response if needed.

The existing browser diagnostics remain available.

Start Scan remains disabled because automated test
generation and execution are not implemented yet.

### Screenshot evidence

Discovery screenshots are generated under:

    backend/artifacts/screenshots/

Screenshot URLs are served through the backend's
restricted screenshot artifact mount.

Generated screenshots are excluded from Git.

### Verification

With the backend and frontend running, execute:

    cd backend
    source .venv/bin/activate

    python -m unittest discover -s tests -v

    python scripts/verify_discovery.py

    python scripts/verify_discovery_frontend.py

    python scripts/verify_demoshop.py

Frontend validation:

    cd frontend
    npm run lint
    npm run build

The verification scripts cover discovery API responses,
selector resolution, product relationships, screenshot
evidence, rejected targets, repeated discovery,
frontend integration and existing application behavior.

### Current limitations

- Discovery inspects only the initial rendered page.
- It does not recursively crawl websites.
- It does not submit forms or modify shopping carts.
- It does not generate or execute functional test cases.
- It does not infer the intentional DemoShop defects.
- It does not integrate with an LLM.
- It does not persist discovery results in a database.
- It supports controlled, explicitly authorized targets only.
- Deployment origins and network policies require separate
  configuration and verification.


## Phase 5 — Deterministic Test Execution Engine

ShipGuard AI includes a reusable browser-based test execution
engine that executes validated JSON test plans independently
of an AI model.

### Capabilities

- Strict Pydantic test plan validation.
- Deterministic Playwright browser automation.
- Isolated browser contexts for individual test cases.
- Restricted navigation and network requests.
- Configurable execution timeouts.
- Structured step-level and test-level results.
- Failure screenshots and expected-versus-actual evidence.
- JavaScript and network error collection.
- Frontend execution diagnostics and result filtering.

### Supported operations

| Operation | Purpose |
| --- | --- |
| navigate | Navigate to an authorized destination |
| click | Click a selected element |
| fill | Populate an input field |
| assert_visible | Verify element visibility |
| assert_hidden | Verify element is hidden or absent |
| assert_text | Verify element text |
| assert_count | Verify matching element count |
| assert_value | Verify input value |
| assert_url | Verify the current page URL |
| assert_http_status | Verify observed HTTP status |

### Execution statuses

- PASSED: All required assertions succeeded.
- FAILED: Observed behavior violated an assertion.
- INVALID_TEST: Invalid test instructions.
- ERROR: Execution infrastructure error.
- INCONCLUSIVE: Insufficient evidence.
- SKIPPED: Test was not executed.

### API endpoints

- POST /api/execute-tests
- GET /api/dev/demoshop-test-plan

### Verified regression baseline

| Test case | Buggy | Fixed |
| --- | --- | --- |
| Homepage loads | PASS | PASS |
| Empty credentials rejected | PASS | PASS |
| Invalid email rejected | PASS | PASS |
| Incorrect password rejected | FAIL | PASS |
| Search returns matching products | FAIL | PASS |
| Product added to cart | PASS | PASS |
| Cart total reflects quantity | FAIL | PASS |
| About page loads successfully | FAIL | PASS |

| Metric | Buggy | Fixed |
| --- | ---: | ---: |
| Total tests | 8 | 8 |
| Passed | 4 | 8 |
| Failed | 4 | 0 |
| Pass rate | 50% | 100% |

The four failures in the buggy environment are intentional
controlled defects.

### Backend verification

Run from the backend directory with the virtual environment
activated and both development servers running:

```bash
python -m unittest discover -s tests -v
python -u -m scripts.verify_testing_browser
python -u -m scripts.verify_demoshop_suite
python -u -m scripts.verify_execution_frontend
```

### Frontend verification

Run from the frontend directory:

```bash
npm run lint
npm run build
```

### Current limitations

- Execution is restricted to configured authorized environments.
- Test plans support a bounded set of browser operations.
- Arbitrary generated executable code is not supported.
- AI-powered test generation is not yet integrated.
- Persistent execution history is not yet implemented.
- The primary Start Scan workflow is not yet enabled.

The execution engine is intentionally independent of the
future AI test planner, allowing test plans to be validated,
executed and verified deterministically.

