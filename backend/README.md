# Backend

The backend is a FastAPI application.

## Structure

- `app/main.py`: application setup and `/api/health`
- `app/config.py`: environment-backed CORS configuration
- `app/database.py`: SQLAlchemy engine and session dependency
- `app/models.py`: ticket enums, constraints, indexes, and timestamps
- `app/schemas.py`: Pydantic ticket and dashboard contracts
- `app/crud.py`: database operations
- `app/routers/tickets.py`: ticket REST endpoints
- `app/routers/dashboard.py`: dashboard statistics endpoint
- `tests/`: backend pytest coverage

## Environment

The backend loads `/.env` from the repository root when present. `DATABASE_URL` may point to SQLite or another SQLAlchemy database. Local `.env` files are ignored and must not contain committed credentials.

AI analysis reads `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_TIMEOUT_SECONDS` from environment variables. Provider calls receive only ticket title and complaint description.

## Rules

- APIs use `/api`.
- Use Pydantic for external input validation and SQLAlchemy/database constraints for persistence invariants.
- Keep provider calls behind a service interface and out of ticket create/status paths.
- Never log customer, complaint, provider, or secret data.

## Commands

```powershell
uv sync
uv run uvicorn app.main:app --app-dir backend --reload --port 8000
uv run ruff check .
uv run pytest -q
```
