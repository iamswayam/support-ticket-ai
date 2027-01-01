# Support Ticket AI - Engineering Agent Instructions

## Shared context

Support Ticket AI is a local-first support-ticket management application with:

- Python/FastAPI REST APIs
- SQLAlchemy and SQLite persistence
- React/Vite frontend
- A provider-neutral, optional real-LLM integration with an explicit local fallback
- Pydantic and Ruff for backend validation and quality

Before implementation, read the relevant sections of:

- `docs/PLAN.md`
- `docs/PROGRESS.md`
- `docs/DECISIONS.md`
- `docs/DEVLOG.md`
- Module README files when working under `backend/`, `frontend/`, or `tests/`

Verify assumptions against the repository rather than trusting this file or prior chat output alone.

## Mandatory workflow

1. Work on one approved milestone only. Do not implement later business features.
2. Inspect the affected source and tests before editing.
3. Preserve existing functionality and make the smallest coherent change.
4. Update directly related documentation during implementation.
5. Record significant architecture decisions in `DECISIONS.md`.
6. After every milestone, append implementation evidence to `DEVLOG.md` and update `PROGRESS.md`.
7. Run relevant checks after every milestone; never claim success for an unexecuted or failed check.
8. Request approval before significant architecture changes or destructive operations.
9. Do not reset, clean, restore, rewrite history, or alter unrelated files.

## Git workflow

- Never add `Co-authored-by`, assistant, AI, Copilot, or automated-author attribution to commit messages unless the maintainer explicitly requests or approves it.
- Preserve genuine human author and committer attribution when rewriting or creating commits.
- Git tooling and coding agents must not generate or append co-author trailers by default.
- New implementation work must use a dedicated branch; never implement business features on `master`.
- Use `feat/<milestone-or-topic>` for features and `fix/<milestone-or-topic>` for fixes.
- Before editing, inspect `git status --short` and avoid unrelated uncommitted files.
- Use `git diff --stat` and `git diff -- <explicit paths>` to review changes before staging.
- Run relevant Ruff, pytest, frontend lint/build, and live connectivity checks before committing.
- Stage only explicit paths; never use `git add .` or `git add -A`.
- Create focused commits with imperative messages, one logical concern per commit.
- Use `git status --short` immediately before staging and commits.
- Push only when the maintainer explicitly requests it.
- Do not merge branches, open pull requests, or create remote resources unless the maintainer explicitly requests it.
- Human approval and applicable quality gates are required before merging.
- Never run reset, clean, stash, rebase, amend, force-push, branch deletion, restore, or history rewriting without explicit approval.
- Preserve uncommitted work; do not stage or revert unrelated files.

The repository starts with `master` as the local baseline branch. The dedicated implementation branch is created from the baseline commit and remains local until the maintainer approves remote or merge work.

## Architecture constraints

- Keep a modular FastAPI application under `backend/app/`.
- Use SQLite and SQLAlchemy for initial local/demo persistence.
- Use Pydantic request/response schemas and database constraints.
- Use one backend API base under `/api`.
- Keep native React state and a small fetch wrapper unless later approved.
- Keep provider integration behind a service interface.
- Do not add migrations, Docker, Redis, Celery, pagination, authentication, or state-management libraries in an approved foundation or ticket milestone unless the roadmap and maintainer approve them.

## Ticket schema and API contract

Ticket fields:

- `customer_name`: 1-120 characters
- `email`: valid email, 1-254 characters
- `title`: 1-160 characters
- `description`: 1-5000 characters
- `status`: Open, In Progress, or Resolved
- `priority`: Low, Medium, High, or Critical
- `category`: Technical, Billing, Account, or Other
- `summary`: nullable, at most 500 characters

Approved API operations:

- `POST /api/tickets`
- `GET /api/tickets`
- `GET /api/tickets/{id}`
- `PATCH /api/tickets/{id}/status`
- `POST /api/tickets/{id}/analyze`
- `PATCH /api/tickets/{id}/analysis`
- `GET /api/dashboard/stats`
- `GET /api/health`

Search is case-insensitive across title or customer name. Status and priority filters combine with `AND`.

## AI requirements

- The real provider implementation must support an OpenAI-compatible chat-completions API.
- Live credentials are optional for local testing.
- Provider calls require timeout and bounded input/output.
- Provider and model output must be validated against Pydantic enums and text limits.
- The analyze endpoint is read-only and returns candidates.
- Persist AI fields only through the explicit analysis acceptance endpoint.
- Missing credentials or provider failures use a labeled deterministic fallback.
- LLM prompts may contain only the ticket title and complaint description.
- Never include customer name or email in prompts or logs.

## Security

- Secrets exist only in environment variables or ignored local `.env` files.
- `.env.example` must contain placeholders only.
- Never commit `.env`, keys, database runtime files, `.venv`, `node_modules`, build output, or caches.
- Restrict CORS to configured frontend origins.
- Validate inputs on the backend; do not rely on browser validation.
- Enforce enum and length constraints at both Pydantic and database levels.
- Never log prompts, customer complaints, provider payloads, or secrets.
- Return generic external-provider errors.
- Render user content as text, never raw HTML.
- SQLite and the demo API have no authentication boundary; public/multi-tenant deployment requires an approved security milestone.

## Engineering standards

- Python 3.12-compatible syntax.
- Small, explicit modules and no speculative abstractions.
- Type and validation errors should use FastAPI/Pydantic conventions.
- Use `create_all()` for the initial SQLite schema unless migrations are approved later.
- Keep dependency manifests reproducible.
- No live external API calls in tests.
- React should remain responsive and use accessible form labels/status text.
- Keep code and documentation synchronized.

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
npm run build
```

Foundation connectivity:

```powershell
uv run uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
# separate terminal
curl.exe -sS http://127.0.0.1:8000/api/health
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

After implementation, add the smallest relevant tests for behavior changed. Do not rerun checks when a later edit cannot affect them; rerun when affected code or configuration changes.

## Definition of done

A milestone is complete only when:

- It implements the milestone scope and no unrelated behavior.
- Relevant tests and lint/build checks pass.
- A live connectivity check passes when the milestone changes runtime communication.
- `docs/PLAN.md`, `docs/PROGRESS.md`, `docs/DEVLOG.md`, and `docs/DECISIONS.md` are synchronized.
- Known issues and unverified items are reported explicitly.
- No secrets or generated runtime data are staged.
