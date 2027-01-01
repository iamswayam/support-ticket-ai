# Support Ticket AI - Development Log

## 2027-01-01

### Documentation and persistent-context setup

Affected files:

- `AGENTS.md`
- `PLAN.md`
- `PROGRESS.md`
- `DEVLOG.md`
- `DECISIONS.md`
- `README.md`
- `.github/copilot-instructions.md`
- `backend/README.md`
- `frontend/README.md`

Purpose:

- Preserve the approved architecture and complete the project's persistent engineering context.
- Separate foundation status from later implementation milestones.
- Add a coding-agent entry point that references the shared rules.

Verification:

- Repository state and toolchain reviewed with `git status -sb`, `git status --short`, and executable `--version` commands.
- Existing foundation checks remain part of the source-of-truth evidence.

### Foundation implementation

Affected files:

- `AGENTS.md`
- `README.md`
- `.env.example`
- `.gitignore`
- `pyproject.toml`
- `uv.lock`
- `backend/app/__init__.py`
- `backend/app/main.py`
- `backend/app/config.py`
- `backend/tests/test_health.py`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/.env.example`
- `frontend/src/App.jsx`
- `frontend/src/App.css`
- `frontend/src/api/health.js`
- `frontend/README.md`

Implementation:

- Created FastAPI application and mandatory `GET /api/health`.
- Created React/Vite foundation with backend health connectivity.
- Installed backend and frontend dependencies using uv and npm.
- Added Ruff, pytest, environment, and ignore configuration.

Verification commands and actual results:

```text
git status -sb
## No commits yet on master

python --version
Python 3.12.3

uv --version
uv 0.13.8

node --version
v26.14.0

npm --version
11.21.3

git --version
git version 2.50.0.windows.2

uv run ruff check .
All checks passed!

uv run pytest -q
1 passed

npm run lint
Passed

npm run build
Passed; Vite 8.4.6 production bundle generated

GET http://127.0.0.1:8000/api/health
{"status":"ok"}

GET http://127.0.0.1:5173/
Frontend development page responded
```

One verification warning:

- The pytest run emitted a Starlette deprecation warning about `TestClient` and HTTPX; the test passed.

Unresolved:

- No live LLM credentials.
- Authentication intentionally not implemented.
- Ticket CRUD, dashboard, AI provider, and AI review UI are not implemented.

### Documentation verification and local CORS correction

The documentation milestone found that the live frontend could be started through either `localhost:5173` or `127.0.0.1:5173`, while the default CORS allowlist initially included only `localhost:5173`.

Affected files:

- `.env.example`
- `backend/app/config.py`
- `backend/tests/test_health.py`
- `README.md`

Action:

- Added `http://127.0.0.1:5173` to the default CORS allowlist.
- Added a pytest assertion for the local frontend origin.

Verification:

```text
uv run ruff check .
All checks passed!

uv run pytest -q
2 passed

GET http://127.0.0.1:8000/api/health
{"status":"ok"}

GET http://127.0.0.1:5173/
Frontend development page responded

Documentation relative links
Passed
```

### Milestone 1 - Ticket persistence and APIs

Affected files:

- `backend/app/database.py`
- `backend/app/models.py`
- `backend/app/schemas.py`
- `backend/app/crud.py`
- `backend/app/routers/__init__.py`
- `backend/app/routers/tickets.py`
- `backend/app/routers/dashboard.py`
- `backend/app/main.py`
- `backend/tests/conftest.py`
- `backend/tests/test_health.py`
- `backend/tests/test_tickets.py`
- `backend/README.md`

Implemented:

- SQLAlchemy Ticket model with status, priority, category, summary, timestamps, constraints, and indexes.
- SQLite session management and `create_all()` startup.
- Pydantic create, status, accepted-analysis, ticket response, and dashboard response models.
- Create/list/detail/status/accepted-analysis APIs.
- Case-insensitive title/customer-name search and combined status/priority filters.
- Dashboard aggregate counts.
- In-memory isolated tests for validation, CRUD operations, filtering, status updates, accepted analysis, and dashboard counts.

Verification commands and actual results:

```text
uv run ruff check .
All checks passed!

uv run pytest backend/tests/test_health.py backend/tests/test_tickets.py -q
22 passed

Live backend smoke sequence
Create: HTTP 201
List/search: 1 matching ticket
Status update: Resolved
Accepted analysis: persistence confirmed
Dashboard: {"total":1,"open":0,"resolved":1,"critical":0}
Missing ticket: HTTP 404
```

The review isolated live smoke verification in a system-temporary SQLite file. It was removed after verification. The default repository SQLite file was absent after cleanup and was never used for ticket smoke rows.

Unresolved:

- No live LLM credentials or provider implementation; this milestone does not add provider calls.
- The frontend ticket workflows and AI review UI remain for later milestones.
- Authentication remains intentionally deferred.

### Milestone 1 checkpoint

The implementation passed the source review and was committed locally as `e3393bb` on `feat/m1-ticket-persistence`.

Verification before commit:

- Ruff: passed.
- Focused backend tests: 22 passed.
- Documentation links: passed.
- Diff whitespace: passed.
- Live HTTP smoke: passed using a dedicated temporary SQLite database.
- Default application SQLite file: absent after smoke cleanup.
- Staged secret/artifact scan: no secrets or generated runtime data staged.

No push or merge was performed.

### Baseline commit and feature branch

Actual repository state:

```text
branch before baseline: master
baseline commit: 48a7f350614649e81b62a0920e8c7bb321370eba
commit subject: chore: establish verified project baseline
remote: none configured
feature branch: feat/m1-ticket-persistence
```

Git operations:

- Reviewed `git status -sb`, `git status --porcelain=v1`, branch, history, and remotes.
- Confirmed there was no existing commit or remote.
- Verified `.env`, `.venv`, database files, `node_modules`, and `frontend/dist` are ignored.
- Ran Ruff, pytest, frontend lint, frontend build, and documentation link verification.
- Reviewed the staged diff summary and explicit file list.
- Staged only `.env.example`, `.gitignore`, `.github`, `AGENTS.md`, `README.md`, `backend`, `docs`, `frontend`, `pyproject.toml`, and `uv.lock`.
- Created baseline commit `48a7f350614649e81b62a0920e8c7bb321370eba`.
- Created local branch `feat/m1-ticket-persistence`.

No remote, push, pull request, merge, or business implementation was performed.

### Commit attribution correction

The repository was verified to contain exactly two unpublished local commits and no remote. A recovery reference was created at `refs/recovery/pre-ai-attribution-rewrite`.

Original and replacement commits:

```text
f02b19160fbe669ab4366dbe4c75170ba7994d37
  -> 48a7f350614649e81b62a0920e8c7bb321370eba
  chore: establish verified project baseline

37f6ef1425e03488a44ba2208a67158009819ea3
  -> 65603de64f7529a7126e825a520044bfe46e9563
  docs: record baseline and feature branch
```

Only the generated `Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>` trailers were removed. Human author and committer attribution and commit dates were preserved. Both baseline and feature tree IDs remain unchanged from their original commits.

Persistent instructions now prohibit automatic AI co-author trailers unless explicitly approved.

### Repository organization and Git workflow

The supporting architecture, planning, progress, decisions, and development history documentation is organized under `docs/` to avoid redundant root-level planning files. Root [AGENTS.md](../AGENTS.md), [README.md](../README.md), and [.github/copilot-instructions.md](../.github/copilot-instructions.md) remain repository entry points.

Repository state at review:

```text
branch: master
commits: none
remote: none configured
working tree: foundation and documentation files untracked
```

The repository has no existing history or remote configuration. The next Git operation will create one focused local baseline commit after explicit-path staging and diff review, followed by a dedicated `feat/m1-ticket-persistence` branch.

### Post-Milestone-1 review

Branch: `fix/m1-review-findings`

Affected source and test files:

- `backend/app/config.py`
- `backend/app/database.py`
- `backend/app/main.py`
- `backend/app/schemas.py`
- `backend/tests/conftest.py`
- `backend/tests/test_health.py`
- `backend/tests/test_tickets.py`
- `.github/workflows/ci.yml`

Review classifications and actual fixes:

1. `.env` loading: confirmed. Added project-root `python-dotenv` loading for backend configuration and database startup.
2. Generic JSON 500 response: confirmed. Added an exception handler returning `{"detail":"Internal server error"}` without exception details.
3. SQLite restart persistence: confirmed as lacking a direct test. Added a regression test that writes a ticket, disposes the engine, recreates it, and reads the same ticket.
4. Test isolation: the in-memory test setup was already isolated and did not delete application databases. It was hardened by explicitly setting the test `DATABASE_URL`, overriding the session dependency, and asserting the test engine is in-memory.
5. Documentation/Git state: confirmed. Updated stale branch, remote, merge, and implementation status references.
6. UTC serialization: confirmed. SQLite reloads naive timestamp values, so Pydantic now normalizes timestamps to timezone-aware UTC before serialization.
7. GitHub Actions CI: confirmed absent. Added minimal backend Ruff/pytest and frontend lint/build jobs.

Verification commands and actual results:

```text
uv run ruff check .
All checks passed!

uv run pytest -q
25 passed

frontend npm run lint
Passed

frontend npm run build
Passed

git diff --check
Passed
```

No live external API credentials were used. No application database was deleted or modified by tests or review verification.

### Milestone 2 - Ticket dashboard and management UI

Branch: `feat/m2-ticket-ui`

Affected files:

- `frontend/src/App.jsx`
- `frontend/src/App.css`
- `frontend/src/index.css`
- `frontend/src/api/tickets.js`
- `frontend/src/utils/tickets.js`
- `frontend/src/utils/tickets.test.js`
- `frontend/package.json`
- `frontend/README.md`
- `.github/workflows/ci.yml`
- `docs/PLAN.md`
- `docs/PROGRESS.md`
- `docs/DEVLOG.md`
- `README.md`

Implemented:

- Four-card dashboard for total, open, resolved, and critical tickets.
- Responsive create-ticket form with bounded and accessible validation.
- Ticket list with title/customer search and status/priority filters.
- Inline status updates.
- Loading, empty, API, and validation error states.
- Native React state and fetch wrapper with no new UI dependency.
- Node-based tests for search query, validation, API-error, and timestamp helpers.

Verification commands and actual results:

```text
npm test
6 tests passed

npm run lint
Passed

npm run build
Passed

uv run ruff check .
All checks passed!

uv run pytest -q
25 passed

git diff --check
Passed
```

Git state synchronized with:

- PR #1 merged Milestone 1.
- PR #2 merged review fixes.
- PR #3 merged Milestone 2.
- PR #4 merged Milestone 3.
- PR #5 merged final audit corrections.
- `main` advanced to merge commit `b445d38`.
- Milestone 2 active on `feat/m2-ticket-ui`.

No live LLM credentials or AI-analysis UI were used or implemented.

Live Milestone 2 smoke verification:

```text
Backend health: {"status":"ok"}
Ticket create: HTTP 201
Search/filter: 1 matching ticket
Status update: Resolved
Dashboard: {"total":1,"open":0,"resolved":1,"critical":0}
Frontend development server: responding
Temporary SQLite file: removed
Default application SQLite file: absent
```

### Milestone 3 - Groq provider integration

Branch: `feat/m3-ai-integration`

Implemented:

- Provider-neutral analysis service using Groq's OpenAI-compatible chat-completions API.
- Configured model `openai/gpt-oss-20b` from environment variables.
- Strict JSON Schema structured output with Pydantic enum and text validation.
- Deterministic labeled fallback for missing credentials and provider failures.
- Candidate-only `POST /api/tickets/{id}/analyze` endpoint.
- Human review and explicit accept UI for summary, category, and priority.

Verification:

```text
uv run ruff check .
All checks passed!

uv run pytest -q
36 passed

npm test
7 passed

npm run lint
Passed

npm run build
Passed

Synthetic Groq live smoke
source: llm
provider_error: none
category: returned by actual provider
priority: returned by actual provider
```

Customer name and email were excluded from provider prompts. The live smoke used a temporary SQLite database and synthetic ticket data. The temporary resource was removed and the existing application database was not modified.

Browser acceptance verification was manually approved and confirmed the dashboard, create form, search/filter controls, status updates, loading/error states, and responsive layout.

### Milestone 3 manual browser and live provider verification

Manual browser acceptance was approved after all eight checks passed:

1. Ticket creation and list synchronization.
2. Live Groq analysis produced a labeled `llm` result.
3. Summary could be reviewed and edited.
4. Category could be reviewed and changed.
5. Priority could be reviewed and changed.
6. Human acceptance persisted the selected analysis fields.
7. Discard left persisted ticket analysis unchanged.
8. Dashboard and ticket state remained synchronized after acceptance.

The live smoke used synthetic ticket data and locally configured credentials. The provider result was verified as `source=llm` rather than `fallback`.

### Post-Milestone-3 architecture audit

Post-audit corrections and verification:

- Provider prompts now isolate ticket title and description inside untrusted delimiters.
- Ticket title and description are bounded and redacted for email, phone, card/account, SSN, IP, secret, customer-name, and name-labeled values before provider transmission.
- Structured provider responses are limited by response-body size and bounded tokens/timeouts.
- `AnalysisCandidate` strips and rejects whitespace-only summaries.
- Async analysis database lookup is offloaded through FastAPI threadpool.
- Frontend stale-response guards cover list/filter and analysis requests.
- Pending analysis no longer shows a fallback source label before provider/fallback resolution.
- CI verifies the lockfile, installed Python dependency consistency, frontend tests, frontend production dependency audit, backend Ruff/tests, and frontend lint/build.
- Post-audit synthetic Groq smoke returned `source=llm`, `provider_error=none`, category `Account`, and priority `High`.
- Existing application data and credentials were not modified or exposed.
- Browser acceptance verified live provider analysis, human acceptance, persisted category/priority/summary, status update, and dashboard synchronization using a temporary SQLite database.
- Browser and live smoke default database checks were performed read-only or against explicitly isolated temporary resources.

### Remaining verification gaps

Default database investigation:

- The browser acceptance ticket was created in an explicitly isolated temporary database and did not appear in the default database.
- A later read of the default database showed rows for `Delivery Issue`, `Dispatch Issue`, and `Duplicate payment charged`.
- The third row is identified by its timestamp and synthetic title/identity as from a prior live HTTP smoke or test, not the browser acceptance ticket.
- Existing database records were not deleted or modified.

Test isolation correction:

- Tests set `DATABASE_URL=sqlite+pysqlite:///:memory:` before app imports.
- `isolate_database` is now an autouse fixture.
- The test suite verifies that the application database engine uses `:memory:`.
- A subprocess test verifies that an explicit `DATABASE_URL` is reported as the effective database path.

Actual process restart:

- Process 1 wrote ticket ID 1 to a uniquely created temporary SQLite database.
- The effective engine path was printed and confirmed as the same temporary database.
- Process 1 was stopped.
- Process 2 started with the same database URL.
- Process 2 read the same ID and title successfully, proving persistence across application processes.
- The temporary database directory was removed; the default database was preserved.

Concurrency verification:

- Frontend request guards are covered by unit tests for stale filter, analysis, status and acceptance refresh sequences.
- Backend concurrent status and analysis mutations are tested against independent ticket fields.
- Browser overlap testing verified analysis acceptance and status update do not overwrite independent fields.
- Browser overlap testing verified a status/priority filter hides an In Progress ticket, preventing stale filtered state.
- Stopping the backend during analysis produced a visible Failed to fetch error and Close action instead of a fallback label.

### Milestone 4 - Final acceptance and delivery

Branch: `fix/final-delivery`

Delivery verification:

- Requirement matrix created in `docs/ACCEPTANCE.md`.
- README setup, execution, architecture, demo, security and limitation documentation updated.
- PR #1 through PR #5 reconciled with actual repository history.
- Full backend suite, frontend unit suite, Ruff, frontend lint/build, lockfile and package consistency checks completed.
- Frontend production dependency audit found 0 vulnerabilities.
- Python vulnerability scanning is not implemented and is recorded as an outstanding verification limitation.
- Live browser smoke verified create, filter, analyze, accept, status update and dashboard synchronization.
- Existing application database records were preserved.
- No commit or push has been created for Milestone 4 in this session.
