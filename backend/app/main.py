from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import cors_origins
from .database import engine
from .models import Base
from .routers.dashboard import router as dashboard_router
from .routers.tickets import router as tickets_router

app = FastAPI(title="Support Ticket AI", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

Base.metadata.create_all(bind=engine)
app.include_router(tickets_router)
app.include_router(dashboard_router)


@app.exception_handler(Exception)
async def internal_server_error(request: Request, exc: Exception) -> JSONResponse:
    del request, exc
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
