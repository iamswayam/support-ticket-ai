# Milestone 4 - Acceptance Matrix

| Requirement | Implementation | Evidence | Status |
|---|---|---|---|
| Create ticket | FastAPI create endpoint and React form | Backend create tests; live browser creation | Passed |
| View submitted tickets | Ticket list endpoint and React ticket cards | List/detail tests; live browser list | Passed |
| Search title/customer | Server-side case-insensitive title/name query | Search/filter tests | Passed |
| Filter status/priority | Combined FastAPI query filters and UI selects | Combined filter tests; browser controls | Passed |
| Update status | Status PATCH endpoint and React select | Status mutation tests; browser status update | Passed |
| AI summary | Groq structured response and Pydantic validation | Mock provider tests; live `source=llm` smoke | Passed |
| AI category | Enum-constrained structured category | Mock/live provider tests | Passed |
| AI priority | Enum-constrained structured priority | Mock/live provider tests | Passed |
| Human acceptance | Review panel and separate analysis PATCH endpoint | Browser accept/discard and API tests | Passed |
| Dashboard | Aggregate FastAPI endpoint and four React cards | Dashboard tests; browser/API smoke | Passed |
| Persistence | SQLAlchemy/SQLite `create_all()` and restart smoke | Engine/subprocess and two-process restart verification | Passed |
| Responsive frontend | Native CSS breakpoints | Frontend build and browser viewport checks | Passed |
| REST API | FastAPI routers | API tests and live smoke | Passed |
| Input validation | Pydantic plus SQLite constraints | 41 backend tests | Passed |
| Provider fallback | Missing-key and provider failure fallback labels | Mock fallback tests | Passed |
| Error handling | Generic 500 and UI/API error states | Exception and UI tests | Passed |
| Credentials | Environment-only configuration and `.env.example` | Secret scan and ignored `.env` | Passed |
| Automated tests | Backend pytest and frontend Node tests | 41 backend, 8 frontend tests | Passed |
| CI | GitHub Actions backend/frontend jobs configured for uv sync/lock checks, Ruff, pytest, npm ci, frontend lint/test/build and npm production audit | Workflow configuration reviewed; GitHub run status not independently verified | Partially verified |
| Stale filter mutation refresh | Newest-filter request guards and browser overlap smoke | Unit guard tests and browser status/priority filter smoke | Passed |
| Concurrent analysis/accept/status | Independent fields and actual browser overlap smoke | Backend concurrent mutation tests and browser acceptance/status smoke | Passed |
| Analysis failure state | Draftless analysis panel with request error and Close action | Live browser stop-backend failure smoke | Passed |
| Provider response size | Incremental HTTPX stream limit and 300 output-token bound | Stream-size unit tests and provider implementation review | Passed |

## Known limitations

- Authentication and authorization are not implemented.
- PII redaction is heuristic and not a complete policy engine.
- SQLite is appropriate for local/demo use, not concurrent production deployment.
- Python vulnerability scanning is not configured; dependency consistency and npm production audit are configured.
- Browser automation is smoke-level, not a full visual regression suite.
- Live provider availability depends on credentials, network, model support and rate limits.
