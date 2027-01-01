import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_project_environment(dotenv_path: Path | None = None) -> None:
    load_dotenv(dotenv_path=dotenv_path or PROJECT_ROOT / ".env", override=False)


load_project_environment()


def cors_origins() -> list[str]:
    configured = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    return [origin.strip() for origin in configured.split(",") if origin.strip()]
