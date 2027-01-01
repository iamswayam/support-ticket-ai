import os
import subprocess
import sys
from pathlib import Path

from app.config import load_project_environment
from app.database import engine


def test_test_database_is_isolated() -> None:
    assert os.getenv("DATABASE_URL") == "sqlite+pysqlite:///:memory:"
    assert str(engine.url.database) == ":memory:"


def test_dotenv_loading_supports_explicit_path(tmp_path, monkeypatch) -> None:
    dotenv_file = tmp_path / ".env"
    dotenv_file.write_text("CORS_ORIGINS=http://from-dotenv.test:5173\n", encoding="utf-8")
    monkeypatch.delenv("CORS_ORIGINS", raising=False)

    load_project_environment(dotenv_file)

    assert os.getenv("CORS_ORIGINS") == "http://from-dotenv.test:5173"


def test_database_module_uses_explicit_environment_path(tmp_path) -> None:
    database_path = tmp_path / "effective.db"
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{database_path}"

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.database import engine; print(engine.url.database)",
        ],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )

    assert str(database_path) in result.stdout


def test_health_endpoint(client) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_allows_local_frontend_origin(client) -> None:
    response = client.get(
        "/api/health",
        headers={"Origin": "http://127.0.0.1:5173"},
    )

    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
