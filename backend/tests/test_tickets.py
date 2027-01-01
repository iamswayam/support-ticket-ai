from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import app.routers.tickets as tickets_router_module
import pytest
from app.crud import update_ticket_analysis, update_ticket_status
from app.models import (
    Base,
    Ticket,
    TicketCategory,
    TicketPriority,
    TicketStatus,
)
from app.schemas import TicketAnalysisUpdate, TicketStatusUpdate
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def ticket_payload() -> dict[str, str]:
    return {
        "customer_name": "Asha Rao",
        "email": "asha@example.com",
        "title": "Cannot log in",
        "description": "Password reset does not work.",
    }


def test_create_ticket(client, ticket_payload: dict[str, str]) -> None:
    response = client.post("/api/tickets", json=ticket_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["customer_name"] == "Asha Rao"
    assert body["email"] == "asha@example.com"
    assert body["title"] == "Cannot log in"
    assert body["status"] == "Open"
    assert body["priority"] is None
    assert body["category"] is None
    assert body["summary"] is None
    created_at = datetime.fromisoformat(body["created_at"])
    updated_at = datetime.fromisoformat(body["updated_at"])
    assert created_at.utcoffset() is not None
    assert updated_at.utcoffset() is not None
    assert created_at.utcoffset().total_seconds() == 0
    assert updated_at.utcoffset().total_seconds() == 0


def test_create_rejects_invalid_email(client, ticket_payload: dict[str, str]) -> None:
    ticket_payload["email"] = "not-an-email"

    response = client.post("/api/tickets", json=ticket_payload)

    assert response.status_code == 422


def test_create_rejects_overlong_title(client, ticket_payload: dict[str, str]) -> None:
    ticket_payload["title"] = "x" * 161

    response = client.post("/api/tickets", json=ticket_payload)

    assert response.status_code == 422


@pytest.mark.parametrize("field", ["customer_name", "title", "description"])
def test_create_rejects_whitespace_only_text(
    client,
    ticket_payload: dict[str, str],
    field: str,
) -> None:
    ticket_payload[field] = "   "

    response = client.post("/api/tickets", json=ticket_payload)

    assert response.status_code == 422


def test_list_search_and_filters(client, ticket_payload: dict[str, str]) -> None:
    first = client.post("/api/tickets", json=ticket_payload).json()
    second_payload = {
        "customer_name": "Ben Lee",
        "email": "ben@example.com",
        "title": "Invoice mismatch",
        "description": "A billing charge appears twice.",
    }
    second = client.post("/api/tickets", json=second_payload).json()

    response = client.get(
        "/api/tickets",
        params={"search": "asha", "status": "Open", "priority": "Low"},
    )
    assert response.status_code == 200
    assert response.json() == []

    response = client.patch(
        f"/api/tickets/{first['id']}/analysis",
        json={"summary": "Login issue", "category": "Account", "priority": "Low"},
    )
    assert response.status_code == 200

    response = client.get(
        "/api/tickets",
        params={"search": "asha", "status": "Open", "priority": "Low"},
    )
    assert [ticket["id"] for ticket in response.json()] == [first["id"]]

    response = client.get("/api/tickets", params={"search": "invoice"})
    assert [ticket["id"] for ticket in response.json()] == [second["id"]]


def test_blank_search_is_not_a_filter(client, ticket_payload: dict[str, str]) -> None:
    client.post("/api/tickets", json=ticket_payload)

    response = client.get("/api/tickets", params={"search": "   "})

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_treats_percent_and_underscore_as_literal(
    client,
    ticket_payload: dict[str, str],
) -> None:
    ticket_payload["title"] = "100%_ready"
    client.post("/api/tickets", json=ticket_payload)
    ticket_payload["title"] = "100Xready"
    client.post("/api/tickets", json=ticket_payload)

    response = client.get("/api/tickets", params={"search": "100%_"})

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_combined_status_and_priority_filters(client, ticket_payload: dict[str, str]) -> None:
    first = client.post("/api/tickets", json=ticket_payload).json()
    client.patch(
        f"/api/tickets/{first['id']}/analysis",
        json={"summary": "Account issue", "category": "Account", "priority": "Critical"},
    )

    second_payload = {
        "customer_name": "Ben Lee",
        "email": "ben@example.com",
        "title": "Billing issue",
        "description": "A charge needs review.",
    }
    second = client.post("/api/tickets", json=second_payload).json()
    client.patch(
        f"/api/tickets/{second['id']}/analysis",
        json={"summary": "Billing issue", "category": "Billing", "priority": "Critical"},
    )
    client.patch(
        f"/api/tickets/{second['id']}/status",
        json={"status": "Resolved"},
    )

    response = client.get(
        "/api/tickets",
        params={"status": "Resolved", "priority": "Critical"},
    )

    assert response.status_code == 200
    assert [ticket["id"] for ticket in response.json()] == [second["id"]]


def test_get_missing_ticket(client) -> None:
    response = client.get("/api/tickets/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket not found"}


def test_status_update_missing_ticket(client) -> None:
    response = client.patch(
        "/api/tickets/999/status",
        json={"status": "Resolved"},
    )

    assert response.status_code == 404


def test_analysis_update_missing_ticket(client) -> None:
    response = client.patch(
        "/api/tickets/999/analysis",
        json={"summary": "Missing", "category": "Other", "priority": "Low"},
    )

    assert response.status_code == 404


def test_update_status(client, ticket_payload: dict[str, str]) -> None:
    created = client.post("/api/tickets", json=ticket_payload)
    ticket_id = created.json()["id"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "In Progress"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"


def test_update_status_rejects_invalid_value(client, ticket_payload: dict[str, str]) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "Closed"},
    )

    assert response.status_code == 422


def test_accept_analysis_persists_reviewed_fields(client, ticket_payload: dict[str, str]) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/analysis",
        json={
            "summary": "Customer cannot reset a password.",
            "category": "Account",
            "priority": "High",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == "Customer cannot reset a password."
    assert body["category"] == TicketCategory.ACCOUNT.value
    assert body["priority"] == TicketPriority.HIGH.value

    detail = client.get(f"/api/tickets/{ticket_id}")
    assert detail.json()["summary"] == body["summary"]


def test_status_and_analysis_updates_preserve_one_another(
    client,
    ticket_payload: dict[str, str],
) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    status_response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "Resolved"},
    )
    analysis_response = client.patch(
        f"/api/tickets/{ticket_id}/analysis",
        json={
            "summary": "Login reset support required.",
            "category": "Account",
            "priority": "High",
        },
    )

    assert status_response.status_code == 200
    assert analysis_response.status_code == 200

    status_response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "In Progress"},
    )
    detail = client.get(f"/api/tickets/{ticket_id}").json()

    assert status_response.status_code == 200
    assert detail["status"] == "In Progress"
    assert detail["summary"] == "Login reset support required."
    assert detail["category"] == "Account"
    assert detail["priority"] == "High"


def test_accept_analysis_rejects_invalid_values(client, ticket_payload: dict[str, str]) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/analysis",
        json={"summary": "Issue", "category": "Security", "priority": "Urgent"},
    )

    assert response.status_code == 422


def test_accept_analysis_rejects_blank_summary(client, ticket_payload: dict[str, str]) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/analysis",
        json={"summary": "   ", "category": "Other", "priority": "Low"},
    )

    assert response.status_code == 422


def test_dashboard_stats(client, ticket_payload: dict[str, str]) -> None:
    first = client.post("/api/tickets", json=ticket_payload).json()
    second_payload = {
        "customer_name": "Ben Lee",
        "email": "ben@example.com",
        "title": "Invoice mismatch",
        "description": "A billing charge appears twice.",
    }
    second = client.post("/api/tickets", json=second_payload).json()

    client.patch(
        f"/api/tickets/{second['id']}/status",
        json={"status": "Resolved"},
    )
    client.patch(
        f"/api/tickets/{second['id']}/analysis",
        json={"summary": "Duplicate invoice charge", "category": "Billing", "priority": "Critical"},
    )

    response = client.get("/api/dashboard/stats")

    assert response.status_code == 200
    assert response.json() == {"total": 2, "open": 1, "resolved": 1, "critical": 1}
    assert first["status"] == TicketStatus.OPEN.value


def test_generic_internal_error(client, ticket_payload: dict[str, str], monkeypatch) -> None:
    def fail_create_ticket(*args, **kwargs):
        raise RuntimeError("sensitive internal failure")

    monkeypatch.setattr(tickets_router_module, "create_ticket", fail_create_ticket)

    response = client.post("/api/tickets", json=ticket_payload)

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "sensitive" not in response.text


def test_concurrent_status_and_analysis_preserve_independent_fields(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'concurrent.db'}"
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with session_factory() as session:
        ticket = Ticket(
            customer_name="Concurrent User",
            email="concurrent@example.com",
            title="Concurrent synthetic ticket",
            description="Concurrent status and analysis verification.",
            status=TicketStatus.OPEN,
        )
        session.add(ticket)
        session.commit()
        ticket_id = ticket.id

    def update_status() -> TicketStatus:
        with session_factory() as session:
            ticket = session.scalar(select(Ticket).where(Ticket.id == ticket_id))
            updated = update_ticket_status(
                session,
                ticket,
                TicketStatusUpdate(status=TicketStatus.RESOLVED),
            )
            return updated.status

    def update_analysis() -> str:
        with session_factory() as session:
            ticket = session.scalar(select(Ticket).where(Ticket.id == ticket_id))
            updated = update_ticket_analysis(
                session,
                ticket,
                TicketAnalysisUpdate(
                    summary="Concurrent analysis accepted.",
                    category=TicketCategory.ACCOUNT,
                    priority=TicketPriority.HIGH,
                ),
            )
            return updated.summary

    with ThreadPoolExecutor(max_workers=2) as executor:
        status_future = executor.submit(update_status)
        analysis_future = executor.submit(update_analysis)
        status_future.result()
        analysis_future.result()

    with session_factory() as session:
        ticket = session.scalar(select(Ticket).where(Ticket.id == ticket_id))
        assert ticket.status == TicketStatus.RESOLVED
        assert ticket.summary == "Concurrent analysis accepted."
        assert ticket.category == TicketCategory.ACCOUNT
        assert ticket.priority == TicketPriority.HIGH

    engine.dispose()


def test_sqlite_ticket_survives_engine_restart(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'persistence.db'}"
    first_engine = create_engine(database_url)
    Base.metadata.create_all(first_engine)
    first_session_factory = sessionmaker(bind=first_engine, autoflush=False, autocommit=False)

    with first_session_factory() as session:
        ticket = Ticket(
            customer_name="Persistent User",
            email="persistent@example.com",
            title="Persistent ticket",
            description="This ticket should survive a restart.",
            status=TicketStatus.OPEN,
        )
        session.add(ticket)
        session.commit()
        ticket_id = ticket.id

    first_engine.dispose()

    second_engine = create_engine(database_url)
    second_session_factory = sessionmaker(bind=second_engine, autoflush=False, autocommit=False)
    with second_session_factory() as session:
        persisted = session.scalar(select(Ticket).where(Ticket.id == ticket_id))

        assert persisted is not None
        assert persisted.title == "Persistent ticket"
        assert persisted.status == TicketStatus.OPEN

    second_engine.dispose()


def test_analyze_endpoint_is_missing_ticket_read_only(client) -> None:
    response = client.post("/api/tickets/999/analyze")

    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket not found"}


def test_analyze_endpoint_returns_candidate_without_writing(
    client,
    ticket_payload: dict[str, str],
    monkeypatch,
) -> None:
    ticket_id = client.post("/api/tickets", json=ticket_payload).json()["id"]

    async def mock_analyze_ticket(ticket):
        return {
            "summary": "Candidate summary",
            "category": "Account",
            "priority": "High",
            "source": "llm",
            "provider_error": None,
        }

    monkeypatch.setattr(tickets_router_module, "analyze_ticket", mock_analyze_ticket)

    response = client.post(f"/api/tickets/{ticket_id}/analyze")

    assert response.status_code == 200
    assert response.json()["source"] == "llm"
    detail = client.get(f"/api/tickets/{ticket_id}").json()
    assert detail["summary"] is None
    assert detail["category"] is None
    assert detail["priority"] is None
