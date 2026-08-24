from app.database import Base, SessionLocal, engine
from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    CallStatus,
)
from app.services.allocation import allocate_call
from app.services.call_lifecycle import (
    start_call,
    mark_call_ringing,
    mark_call_connected,
    complete_call,
    fail_call,
)


def setup_module():
    Base.metadata.create_all(bind=engine)


def test_call_lifecycle_complete():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Lifecycle Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Lifecycle Borrower",
            phone_number="5550002001",
            active=True,
            status=BorrowerStatus.AVAILABLE,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(
            db,
            "lifecycle-complete-1",
        )

        assert call is not None
        assert call.status == CallStatus.RESERVED

        start_call(db, call)

        assert call.status == CallStatus.DIALING
        assert agent.status == AgentStatus.ON_CALL
        assert borrower.status == BorrowerStatus.IN_CALL

        mark_call_ringing(db, call)
        assert call.status == CallStatus.RINGING

        mark_call_connected(db, call)
        assert call.status == CallStatus.CONNECTED

        complete_call(db, call)

        assert call.status == CallStatus.COMPLETED
        assert agent.status == AgentStatus.WRAP_UP
        assert borrower.status == BorrowerStatus.COMPLETED
        assert borrower.last_contacted_at is not None


def test_call_lifecycle_failure():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Failure Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Failure Borrower",
            phone_number="5550002002",
            active=True,
            status=BorrowerStatus.AVAILABLE,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(
            db,
            "lifecycle-failure-1",
        )

        assert call is not None
        assert call.status == CallStatus.RESERVED

        start_call(db, call)

        assert call.status == CallStatus.DIALING

        fail_call(db, call)

        assert call.status == CallStatus.FAILED
        assert agent.status == AgentStatus.AVAILABLE
        assert borrower.status == BorrowerStatus.AVAILABLE