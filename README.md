# ShipGuard AI

AI-powered automated website testing and debugging agent.

## Overview

ShipGuard AI is a full-stack application designed to automate
website inspection, test case generation, browser-based testing,
failure analysis and regression testing.

Users provide an authorized website URL and optional functional
requirements. The application generates structured test cases
using an LLM and executes them through Playwright.

AI handles test planning and failure analysis, while deterministic
browser actions and assertions determine actual test outcomes.

## Planned Features

- Automated website inspection and DOM extraction
- AI-generated structured test cases
- Pydantic-based test plan validation
- Deterministic browser test execution
- Screenshot and browser error evidence
- Expected versus actual behavior reporting
- AI-generated failure explanations and suggested fixes
- Persistent scan history
- Regression testing using previously generated test plans

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Browser Automation | Playwright, Chromium |
| AI Integration | Gemini API |
| Schema Validation | Pydantic |
| Database | SQLite |
| Version Control | Git, GitHub |

## Planned Architecture

The application follows a modular monolithic architecture.

The React frontend communicates with a FastAPI backend.
The backend coordinates website inspection, AI test planning,
schema validation, browser execution, evidence collection,
failure analysis and result persistence.

## Demo Environment

DemoShop will provide two controlled testing environments:

- /demo/buggy
- /demo/fixed

Both versions will share the same interface and element selectors.
The buggy version will contain intentional functional defects,
while the fixed version will implement the expected behavior.

These environments will support reproducible testing and
regression verification.

## Security and Reliability

- Testing is restricted to authorized environments.
- AI-generated instructions are validated before execution.
- Arbitrary AI-generated code is never executed.
- Browser tests use isolated contexts and execution timeouts.
- API keys and credentials remain on the backend.
- Test outcomes are based on actual execution evidence.
- Website content is treated as untrusted input.

## Development Status

Phase 0: Development environment and version control setup.

Application implementation has not started.

## Development Approach

The project is developed incrementally with verification at
each milestone and meaningful Git commits throughout development.
