# Frontend

The React/Vite frontend provides the initial foundation health screen. It calls `GET /api/health` and displays backend connectivity.

## Structure

- `src/App.jsx`: foundation UI and health state
- `src/api/health.js`: backend health fetch wrapper
- `src/App.css`: foundation styles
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
npm run build
npm run preview
```

The foundation does not yet implement ticket CRUD, dashboard cards, filters, or AI review UI.
