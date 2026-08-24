from app.database import Base, SessionLocal, engine
from app.models import Agent, AgentStatus, Borrower, Call, CallStatus
from app.services.allocation import allocate_call


def setup_module():
    Base.metadata.create_all(bind=engine)


def test_allocate_call():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Allocation Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Test Borrower",
            phone_number="5550001001",
            active=True,
        )

        db.add_all([agent, borrower])


def test_call_is_created_from_available_agent_and_borrower():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Second Allocation Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Second Test Borrower",
            phone_number="5550001002",
            active=True,
        )

        db.add_all([agent, borrower])

    with SessionLocal.begin() as db:
        call = allocate_call(
            db,
            "allocation-test-001",
        )

        assert call is not None
        assert call.status == CallStatus.RESERVED
        assert call.agent_id is not None
        assert call.borrower_id is not None