from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Agent, AgentStatus, Borrower, BorrowerStatus


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_allocate_call_endpoint():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="API Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="API Borrower",
            phone_number="5552000001",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        agent_id = agent.id
        borrower_id = borrower.id

    response = client.post(
        "/calls/allocate",
        json={"idempotency_key": "api-test-001"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "reserved"
    assert data["agent_id"] == agent_id
    assert data["borrower_id"] == borrower_id
    assert data["idempotency_key"] == "api-test-001"
