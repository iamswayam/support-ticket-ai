from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import cors_origins

app = FastAPI(title="Support Ticket AI", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
