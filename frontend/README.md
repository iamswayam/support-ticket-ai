# Frontend

The React/Vite frontend implements the Milestone 2 dashboard and ticket-management UI.

It displays dashboard counts, creates tickets, searches and filters tickets, and updates ticket status through the existing REST API.

Each ticket can request AI analysis. Results appear in a review panel and persist only after Accept analysis is selected.

## Structure

- `src/App.jsx`: dashboard and ticket-management workflows
- `src/api/tickets.js`: ticket and dashboard API wrapper
- `src/utils/tickets.js`: query and form helpers
- `src/utils/tickets.test.js`: Node-based helper tests
- `src/App.css`: responsive application styles
- `src/main.jsx`: React entry point

## Development

```powershell
npm install
npm run dev
```

Set `VITE_API_BASE_URL` in `.env` when the backend origin differs from `http://localhost:8000`.

## Verification

```powershell
npm run lint
npm test
npm run build
npm run preview
```
