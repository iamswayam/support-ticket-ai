import pytest
from app.models import TicketCategory, TicketPriority, TicketStatus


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
