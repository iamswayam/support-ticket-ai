# Support Ticket AI

A local-first full-stack support-ticket management application for internal teams.

The project uses FastAPI, SQLAlchemy, SQLite, React, and Vite. Milestones 0-3 are implemented: ticket persistence/APIs, dashboard and ticket management UI, Groq AI analysis, and explicit human approval of AI suggestions.

This is a local demonstration application, not a production-authenticated deployment.

## Documentation

- [docs/README.md](docs/README.md): documentation index
- [docs/PLAN.md](docs/PLAN.md): approved requirements and roadmap
- [docs/PROGRESS.md](docs/PROGRESS.md): current milestone status
- [docs/DEVLOG.md](docs/DEVLOG.md): chronological implementation evidence
- [docs/DECISIONS.md](docs/DECISIONS.md): architecture decisions and trade-offs
- [AGENTS.md](AGENTS.md): engineering and coding-agent workflow
- [backend/README.md](backend/README.md): backend module
- [frontend/README.md](frontend/README.md): frontend module

## Implemented features

- FastAPI ticket APIs with SQLite/SQLAlchemy persistence
- Ticket create, list, detail, search, status/priority filters and status updates
- Dashboard statistics for total, open, resolved and critical tickets
- Groq-backed structured analysis with a deterministic fallback
- React dashboard, ticket management and human approval workflow
- Pydantic validation, environment-only credentials and bounded provider responses

## Prerequisites

- Python 3.12+
- uv
- Node.js
- npm
- Git

Verified foundation tool versions:

- Python 3.12.3
- uv 0.13.8
- Node 26.14.0
- npm 11.21.3
- Git 2.50.0.windows.2

## Setup

Create the Python environment and install locked dependencies:

```powershell
uv sync
```

Create local environment files:

```powershell
Copy-Item .env.example .env
Copy-Item frontend/.env.example frontend/.env
```

Never add real credentials to `.env.example` or commit local `.env` files.

## Run locally

Terminal 1:

```powershell
uv run uvicorn app.main:app --app-dir backend --reload --port 8000
```

Terminal 2:

```powershell
cd frontend
npm run dev
```

Open:

- Frontend: `http://localhost:5173`
- Backend health: `http://localhost:8000/api/health`
- API docs: `http://localhost:8000/docs`

The frontend defaults to `http://localhost:8000`. Override it with `VITE_API_BASE_URL` in `frontend/.env`.

The default backend CORS allowlist includes both `http://localhost:5173` and `http://127.0.0.1:5173`.

## Verification

Backend:

```powershell
uv run ruff check .
uv run pytest -q
```

Frontend:

```powershell
cd frontend
npm run lint
npm test
npm run build
```

GitHub Actions runs the same backend lint/tests and frontend lint/build for pushes and pull requests.

## API endpoints

- `POST /api/tickets`
- `GET /api/tickets?search=&status=&priority=`
- `GET /api/tickets/{id}`
- `PATCH /api/tickets/{id}/status`
- `POST /api/tickets/{id}/analyze`
- `PATCH /api/tickets/{id}/analysis`
- `GET /api/dashboard/stats`
- `GET /api/health`

## Architecture and data flow

- React renders the dashboard, ticket form, filters, status controls, and AI review panel.
- The frontend calls FastAPI REST endpoints through a small fetch wrapper.
- FastAPI validates requests with Pydantic and delegates persistence to SQLAlchemy.
- SQLite stores tickets; Groq analysis sends only bounded title/description text and never persists candidate fields automatically.
- User acceptance calls the separate analysis PATCH endpoint before category, priority, and summary are stored.

## Demonstration

1. Start the backend and frontend with the commands above.
2. Create a synthetic ticket with a public example email.
3. Confirm dashboard totals and open-ticket status.
4. Use title/customer search and status/priority filters.
5. Select Analyze, review the provider/fallback result, edit if needed, and select Accept analysis.
6. Change status and confirm dashboard/list synchronization.
7. Stop or disconnect the provider to verify fallback/failed-analysis messaging.

## Environment variables

Root `.env.example`:

- `APP_ENV`
- `CORS_ORIGINS`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `LLM_MODEL`
- `LLM_TIMEOUT_SECONDS`

LLM configuration is optional for local testing. Live provider credentials are not required for mock tests or the deterministic fallback.

Groq defaults:

- `LLM_BASE_URL=https://api.groq.com/openai/v1`
- `LLM_MODEL=openai/gpt-oss-20b`
- `LLM_TIMEOUT_SECONDS=15`

Set `LLM_API_KEY` in the local `.env` only. Do not commit credentials.

`DATABASE_URL` may point to a SQLite file or another SQLAlchemy-compatible database. For local setup, the default is `sqlite:///./support-ticket-ai.db`.

## Security and limitations

- SQLite is local/demo persistence and not suitable as-is for high-concurrency or multi-instance production.
- Authentication and authorization are not implemented.
- External-provider prompts exclude customer name and email.
- Live provider calls require configured credentials and must not be used in automated tests.
- Authentication and authorization remain intentionally deferred for local demonstration use.
- Provider redaction is heuristic and not a complete PII classification system.
- Python vulnerability scanning is not yet configured; CI distinguishes dependency consistency from vulnerability assessment.
- Live provider availability depends on credentials, network, model support and rate limits.
