# Support Ticket AI

A local-first full-stack support-ticket management application for internal teams.

The project uses FastAPI, SQLAlchemy, SQLite, React, and Vite. Ticket persistence, APIs, dashboard statistics, and the ticket-management UI are implemented; AI workflows remain an approved future milestone.

## Documentation

- [docs/README.md](docs/README.md): documentation index
- [docs/PLAN.md](docs/PLAN.md): approved requirements and roadmap
- [docs/PROGRESS.md](docs/PROGRESS.md): current milestone status
- [docs/DEVLOG.md](docs/DEVLOG.md): chronological implementation evidence
- [docs/DECISIONS.md](docs/DECISIONS.md): architecture decisions and trade-offs
- [AGENTS.md](AGENTS.md): engineering and coding-agent workflow
- [backend/README.md](backend/README.md): backend module
- [frontend/README.md](frontend/README.md): frontend module

## Current foundation

- FastAPI application with `GET /api/health`
- React/Vite frontend with a backend health indicator
- SQLite/SQLAlchemy dependency setup
- Pydantic and email-validator setup
- Environment configuration templates
- Ruff and pytest setup
- npm lint/build setup
- Secret and generated-data exclusions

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

## Environment variables

Root `.env.example`:

- `APP_ENV`
- `CORS_ORIGINS`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `LLM_MODEL`
- `LLM_TIMEOUT_SECONDS`

Only LLM configuration is optional for the foundation. Live provider credentials are not required for local testing.

Groq defaults:

- `LLM_BASE_URL=https://api.groq.com/openai/v1`
- `LLM_MODEL=openai/gpt-oss-20b`
- `LLM_TIMEOUT_SECONDS=15`

Set `LLM_API_KEY` in the local `.env` only. Do not commit credentials.

## Security and limitations

- SQLite is local/demo persistence and not suitable as-is for high-concurrency or multi-instance production.
- Authentication and authorization are not implemented.
- External-provider prompts exclude customer name and email.
- Live provider calls require configured credentials and must not be used in automated tests.
- Ticket dashboard UI and AI analysis/review workflows remain pending future approved milestones.
