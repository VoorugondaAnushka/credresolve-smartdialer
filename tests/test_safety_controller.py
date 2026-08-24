from app.database import SessionLocal
from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
)
from app.services.safety_controller import can_allocate_call


def test_safety_controller_allows_available_agent_and_borrower():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Safety Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Safety Borrower",
            phone_number="5551000001",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        assert can_allocate_call(db, agent, borrower) is True


def test_safety_controller_rejects_inactive_agent():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Inactive Agent",
            status=AgentStatus.AVAILABLE,
            active=False,
        )

        borrower = Borrower(
            name="Safety Borrower",
            phone_number="5551000002",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        assert can_allocate_call(db, agent, borrower) is False


def test_safety_controller_rejects_reserved_agent():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Reserved Agent",
            status=AgentStatus.RESERVED,
            active=True,
        )

        borrower = Borrower(
            name="Safety Borrower",
            phone_number="5551000003",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        assert can_allocate_call(db, agent, borrower) is False


def test_safety_controller_rejects_inactive_borrower():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Safety Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Inactive Borrower",
            phone_number="5551000004",
            status=BorrowerStatus.AVAILABLE,
            active=False,
        )

        db.add_all([agent, borrower])
        db.flush()

        assert can_allocate_call(db, agent, borrower) is False


def test_safety_controller_rejects_borrower_in_call():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Safety Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Busy Borrower",
            phone_number="5551000005",
            status=BorrowerStatus.IN_CALL,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        assert can_allocate_call(db, agent, borrower) is False
