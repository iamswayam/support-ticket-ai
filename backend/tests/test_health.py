import os
from pathlib import Path


def test_test_database_is_isolated() -> None:
    assert os.getenv("DATABASE_URL") == "sqlite+pysqlite:///:memory:"
    assert not Path("support-ticket-ai.db").exists()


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
