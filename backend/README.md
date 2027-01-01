# Backend

The backend is a FastAPI application.

## Structure

- `app/main.py`: application setup and `/api/health`
- `app/config.py`: environment-backed CORS configuration
- `app/` future modules: SQLAlchemy models, Pydantic schemas, ticket CRUD, dashboard, and AI analysis
- `tests/`: backend pytest coverage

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
