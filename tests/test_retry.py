from app.database import SessionLocal
from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    CallStatus,
)
from app.services.allocation import allocate_call
from app.services.retry import retry_failed_call


def test_failed_call_can_be_retried():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Retry Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Retry Borrower",
            phone_number="5554000001",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(db, "retry-test-001")

        assert call is not None
        assert call.attempt_number == 1

        call.status = CallStatus.FAILED
        agent.status = AgentStatus.AVAILABLE
        borrower.status = BorrowerStatus.AVAILABLE

        retried = retry_failed_call(db, call)

        assert retried.status == CallStatus.RESERVED
        assert retried.attempt_number == 2
        assert agent.status == AgentStatus.RESERVED
        assert borrower.status == BorrowerStatus.RESERVED


def test_retry_rejects_non_failed_call():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Retry Agent 2",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Retry Borrower 2",
            phone_number="5554000002",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(db, "retry-test-002")

        assert call is not None

        try:
            retry_failed_call(db, call)
            assert False, "Expected ValueError"
        except ValueError as exc:
            assert "Cannot retry call" in str(exc)


def test_retry_rejects_inactive_agent():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Retry Agent 3",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Retry Borrower 3",
            phone_number="5554000003",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(db, "retry-test-003")

        assert call is not None

        call.status = CallStatus.FAILED
        agent.status = AgentStatus.AVAILABLE
        borrower.status = BorrowerStatus.AVAILABLE
        agent.active = False

        try:
            retry_failed_call(db, call)
            assert False, "Expected ValueError"
        except ValueError as exc:
            assert "agent is inactive" in str(exc)
