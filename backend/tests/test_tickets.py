import pytest
from unittest.mock import patch


@pytest.mark.asyncio
async def test_create_ticket(client):
    with patch("app.api.routes.tickets.process_ticket_ai") as mock_task:
        mock_task.delay.return_value = None
        response = await client.post(
            "/api/v1/tickets",
            json={
                "subject": "My order hasn't arrived",
                "body": "I placed order #12345 two weeks ago and it still hasn't arrived. Tracking shows in transit.",
                "customer_email": "test@example.com",
                "customer_name": "John Test",
            },
        )
    assert response.status_code == 201
    data = response.json()
    assert data["subject"] == "My order hasn't arrived"
    assert data["status"] == "open"
    assert data["ai_processed"] is False


@pytest.mark.asyncio
async def test_list_tickets_requires_auth(client):
    response = await client.get("/api/v1/tickets")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_tickets_authenticated(client, agent_token):
    with patch("app.api.routes.tickets.process_ticket_ai"):
        await client.post(
            "/api/v1/tickets",
            json={
                "subject": "Test ticket",
                "body": "Test ticket body with enough content",
                "customer_email": "list_test@example.com",
            },
        )

    response = await client.get(
        "/api/v1/tickets",
        headers={"Authorization": f"Bearer {agent_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_ticket_not_found(client, agent_token):
    import uuid
    response = await client.get(
        f"/api/v1/tickets/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {agent_token}"},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_resolve_ticket(client, agent_token):
    with patch("app.api.routes.tickets.process_ticket_ai") as mock_task:
        mock_task.delay.return_value = None
        create_resp = await client.post(
            "/api/v1/tickets",
            json={
                "subject": "Resolve me",
                "body": "This ticket needs to be resolved with enough detail.",
                "customer_email": "resolve@example.com",
            },
        )
    ticket_id = create_resp.json()["id"]

    resolve_resp = await client.post(
        f"/api/v1/tickets/{ticket_id}/resolve",
        json={"resolution_notes": "Issue fixed by restarting service."},
        headers={"Authorization": f"Bearer {agent_token}"},
    )
    assert resolve_resp.status_code == 200
    assert resolve_resp.json()["status"] == "resolved"
    assert resolve_resp.json()["resolved_at"] is not None
