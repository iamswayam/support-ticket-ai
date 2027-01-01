# Support Ticket AI - Approved Plan

## 1. Problem

Build an internal support-ticket management application that lets a customer support team:

- Create and review tickets.
- Search and filter tickets.
- Update ticket status.
- View dashboard counts.
- Analyze a ticket with a real or fallback AI provider.
- Review AI suggestions before saving them.

## 2. Requirements

### Mandatory ticket management

- Create with customer name, email, title, and complaint description.
- List all tickets.
- Search by title or customer name.
- Filter by status and priority.
- Update status to Open, In Progress, or Resolved.
- Persist tickets across restarts.

### Mandatory AI analysis

- Produce a concise summary.
- Suggest Technical, Billing, Account, or Other category.
- Suggest Low, Medium, High, or Critical priority.
- Show suggestions for review.
- Save suggestions only after explicit user acceptance.
- Preserve core functionality when the provider is unavailable or malformed.
- Send only title and complaint description to the external provider.

### Mandatory dashboard

- Total tickets
- Open tickets
- Resolved tickets
- Critical-priority tickets

### Mandatory quality and operations

- Responsive React UI.
- Python REST APIs.
- SQLite persistence.
- Input validation and consistent error handling.
- Environment-only credentials.
- Mandatory `GET /api/health`.
- Automated critical backend tests.
- README, architecture, security, and limitation documentation.

## 3. Architecture

### Backend

- FastAPI application in `backend/app/`.
- SQLAlchemy + SQLite.
- Pydantic schemas.
- Small CRUD module for ticket operations.
- Separate provider-neutral AI analysis service.
- Pytest and Ruff.

### Frontend

- React 19 + Vite.
- Native fetch wrapper.
- Component state only unless a later milestone proves a state library necessary.
- Responsive dashboard, list, create form, filters, status control, and AI review panel.

### Persistence

Initial SQLite schema uses `create_all()`:

- `id`
- `customer_name`
- `email`
- `title`
- `description`
- `status`
- `priority`
- `category`
- `summary`
- `created_at`
- `updated_at`

Enforce enum and required-field constraints in both Pydantic and SQLite/SQLAlchemy. Index status and priority. Do not add ordinary text indexes for unstructured case-insensitive substring search.

### API

- `POST /api/tickets`
- `GET /api/tickets?search=&status=&priority=`
- `GET /api/tickets/{id}`
- `PATCH /api/tickets/{id}/status`
- `POST /api/tickets/{id}/analyze`
- `PATCH /api/tickets/{id}/analysis`
- `GET /api/dashboard/stats`
- `GET /api/health`

FastAPI/Pydantic validation errors use 422, missing resources use 404, and unexpected failures use a consistent generic JSON 500 response.

## 4. AI design

Use an OpenAI-compatible chat-completions provider behind an adapter. Configuration uses environment variables:

- `LLM_API_KEY`
- `LLM_BASE_URL`
- `LLM_MODEL`
- `LLM_TIMEOUT_SECONDS`

The provider response is parsed as strict JSON and validated. Provider timeout, network failure, invalid JSON, or invalid enums return:

```json
{
  "summary": "...",
  "category": "Other",
  "priority": "Low",
  "source": "fallback",
  "provider_error": "..."
}
```

The fallback is deterministic and clearly labeled. It is not presented as an LLM result. It never logs or transmits customer name or email.

## 5. Security

- Environment-only credentials.
- `.env.example` placeholders only.
- CORS allowlist.
- Server-side input validation and bounded fields.
- Generic provider errors.
- React text rendering only.
- No complaint/customer/provider logging.
- SQLite is local/demo data, not a public authentication boundary.

## 6. Milestones

### Milestone 0 - Foundation: complete

- Verify Python, uv, Node, npm, and Git.
- Scaffold FastAPI and React/Vite.
- Define dependencies and environment templates.
- Establish mandatory health endpoint.
- Verify backend tests, lint, frontend build, and live connectivity.

### Milestone 1 - Ticket persistence and APIs

Status: complete and merged through PR #1.

- Implement Ticket model and validation.
- Implement create/list/detail/status/analysis-accept mutation endpoints.
- Implement search/filter behavior and dashboard aggregates.
- Add focused API tests.

### Milestone 2 - Ticket UI

Status: complete and merged through PR #3.

- Build dashboard cards.
- Build create and ticket-list workflows.
- Add search/filter/status controls.
- Make layouts responsive.

### Milestone 3 - AI integration
Status: complete and merged through PR #4.

- Implement provider adapter, strict parsing, timeout, fallback, privacy filtering, and candidate endpoint.
- Implement explicit analysis review/accept UI.
- Test provider failure and candidate persistence behavior.

### Milestone 4 - Documentation and review
- Complete setup and architecture documentation.
- Verify end-to-end core workflows.
- Record known limitations and actual test evidence.
- Status: complete on `fix/final-delivery`; awaiting final commit approval.

## 7. Acceptance criteria

- A valid ticket can be created and listed.
- Search matches title or customer name case-insensitively.
- Status and priority filters combine correctly.
- Status updates use only approved enum values.
- Dashboard counts match persisted tickets.
- AI analysis has no database side effect until explicit acceptance.
- Missing credentials and provider failures produce labeled fallback candidates.
- Invalid or oversized input is rejected.
- Customer name and email are excluded from provider prompts.
- Backend tests and lint pass.
- Frontend lint and production build pass.
- Credential-free setup is documented and works.
- `/api/health` responds successfully.

## 8. Explicitly deferred

- Authentication and authorization
- Server database migration
- Alembic migrations
- Docker/Compose
- Redis/Celery
- Pagination/sorting
- Full-text search
- Multi-tenant isolation

## 9. Milestone gate

Do not move to the next milestone until the prior milestone has passing relevant checks, updated progress/devlog evidence, and an explicit approval to proceed when the milestone changes significant scope or architecture.
