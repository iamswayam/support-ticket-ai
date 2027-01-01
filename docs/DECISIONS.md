# Support Ticket AI - Architecture Decisions

## AD-001: FastAPI for REST APIs

Decision:

Use FastAPI with Pydantic and uvicorn.

Reason:

- Native Python and asynchronous API support.
- Automatic request validation and OpenAPI generation.
- Small framework footprint suitable for a 90-minute implementation.

Alternative considered:

Flask. Flask is simple but requires more manual validation and API schema setup.

## AD-002: SQLAlchemy and SQLite

Decision:

Use SQLAlchemy with SQLite and initial `create_all()` startup.

Reason:

- Local persistence with minimal setup.
- SQLAlchemy provides clean repository/domain separation.
- SQLite is sufficient for a demo and single-process use.

Trade-off:

Not suitable for high-concurrency or multi-instance production deployment. Authentication, migrations, and a server database remain future work.

## AD-003: React and Vite

Decision:

Use React 19 with Vite and native component state.

Reason:

- Responsive frontend with rapid local development.
- Native fetch and React state are sufficient for the approved initial scope.
- Avoids an unnecessary global state dependency.

## AD-004: Provider-neutral real LLM adapter

Decision:

Implement an OpenAI-compatible chat-completions provider behind a small service interface, with an explicit deterministic fallback.

Reason:

- Supports real credentials without coupling core ticket behavior to a provider.
- Keeps provider failures nonfatal and testing credential-free.
- A provider-neutral interface leaves room for a later provider implementation.

Privacy constraint:

LLM prompts contain only title and complaint description, never customer name or email.

## AD-005: Candidate-only AI analysis

Decision:

The analyze endpoint has no database side effect. Only a separate accepted-analysis endpoint persists edited fields.

Reason:

- Satisfies human review/acceptance before AI suggestions affect persisted data.
- Allows rejected suggestions to leave existing ticket fields unchanged.

## AD-006: Mandatory health endpoint

Decision:

Expose `GET /api/health` as mandatory foundation functionality.

Reason:

- Provides a simple local connectivity and startup check.
- Separates process availability from future ticket/database functionality.

## AD-007: SQLite text-search approach

Decision:

Do not add ordinary title/customer-name indexes for case-insensitive substring search in the initial implementation.

Reason:

Standard B-tree indexes generally do not improve leading-wildcard `LIKE '%term%'` searches. Status and priority indexes are sufficient for the initial filter workload.

Alternative:

Add SQLite FTS or trigram-specific indexing when search volume requires it.

## AD-008: Dependency policy

Decision:

Keep dependencies limited to FastAPI, SQLAlchemy, Pydantic, email-validator, HTTPX, dotenv, uvicorn, pytest, Ruff, React, and Vite tooling.

Reason:

The foundation and initial requirements do not justify migrations, queues, Docker, authentication, or state-management packages.

## AD-009: Authentication deferred

Decision:

Do not implement authentication in the foundation or early ticket milestones.

Reason:

Authentication is not a stated functional requirement and would add substantial scope. The application is documented as internal/demo-only until a later security milestone.

## AD-010: Flat documentation directory

Decision:

Keep supporting project documentation in a single `docs/` directory.

Reason:

- The repository has no existing documentation convention or committed history.
- A flat directory avoids unnecessary nesting while preserving distinct architecture, planning, progress, decision, and development-history records.
- Root `README.md` and `AGENTS.md` remain discoverable entry points.

## AD-011: Baseline-first Git workflow

Decision:

Create one local baseline commit on `master`, then place implementation work on dedicated `feat/` or `fix/` branches.

Reason:

- The repository is newly initialized and has no existing commit history.
- A baseline commit preserves the verified foundation and makes subsequent milestone diffs reviewable.
- Remote push, pull requests, merge, and branch deletion remain outside this task.

## AD-013: Post-review error and timestamp handling

Decision:

Load project `.env` files at backend startup, return a generic JSON 500 response for unexpected exceptions, and normalize ticket timestamps to UTC in API responses.

Reason:

- Local environment configuration must work outside the working directory.
- Unexpected exceptions must not expose internals.
- SQLite can return naive timestamp values despite UTC-aware application defaults.

## AD-014: Minimal GitHub Actions CI

Decision:

Run backend Ruff/pytest and frontend npm lint/build in GitHub Actions.

Reason:

- It is the smallest automated quality gate matching the repository's existing tools.
- It adds no runtime dependency and does not introduce deployment or release automation.

## AD-015: Groq structured provider and deterministic fallback

Decision:

Use Groq's OpenAI-compatible chat-completions API with `openai/gpt-oss-20b`, strict JSON Schema, Pydantic validation, and a labeled deterministic fallback.

Reason:

- Structured output reduces parsing ambiguity and supports enum/text constraints.
- Groq is accessed through the existing HTTPX dependency and environment-only configuration.
- Customer name and email are omitted from provider prompts.
- Explicit fallback labels keep provider failures from breaking ticket workflows.

Trade-off:

Live provider availability depends on credentials, network, model support, and rate limits. Provider failures are surfaced as fallback candidates rather than stored automatically.

## AD-16: Post-audit provider and frontend bounds

Decision:

Redact likely sensitive values, isolate untrusted ticket text, cap provider response size/output, validate whitespace, and sequence frontend async responses.

Reason:

- Ticket titles/descriptions may contain PII or prompt-injection text.
- Provider responses are untrusted until Pydantic validation.
- Async and UI race paths must not apply stale or premature fallback state.

Accepted limitation:

Regex-based redaction is not a substitute for policy classification or general PII discovery. Human review and provider consent remain required for real customer data.

## AD-012: Isolated test and smoke databases

Decision:

Use in-memory SQLite for pytest and a dedicated temporary SQLite file for live HTTP smoke testing.

Reason:

- Tests and smoke data must never create or modify the default application database.
- Temporary resources are bounded to verification and can be cleaned explicitly.
- This preserves existing application data and makes tests reproducible.
