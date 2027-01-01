import os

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
