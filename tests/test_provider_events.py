from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
)
from app.services.provider_events import process_provider_event


def create_call(db):
    agent = Agent(
        name="Provider Agent",
        status=AgentStatus.ON_CALL,
        active=True,
    )

    borrower = Borrower(
        name="Provider Borrower",
        phone_number="5550002001",
        status=BorrowerStatus.IN_CALL,
        active=True,
    )

    db.add_all([agent, borrower])
    db.flush()

    call = Call(
        agent_id=agent.id,
        borrower_id=borrower.id,
        status=CallStatus.DIALING,
        attempt_number=1,
        provider_call_id="provider-call-1",
        idempotency_key="call-1",
    )

    db.add(call)
    db.flush()

    return call, agent, borrower


def test_provider_event_is_processed(db):
    call, agent, borrower = create_call(db)

    event = process_provider_event(
        db,
        event_id="event-1",
        provider_call_id="provider-call-1",
        event_type="RINGING",
        payload="{}",
    )

    assert event.status.value == "processed"
    assert call.status == CallStatus.RINGING


def test_duplicate_provider_event_is_idempotent(db):
    call, agent, borrower = create_call(db)

    first = process_provider_event(
        db,
        event_id="duplicate-event",
        provider_call_id="provider-call-1",
        event_type="RINGING",
        payload="{}",
    )

    second = process_provider_event(
        db,
        event_id="duplicate-event",
        provider_call_id="provider-call-1",
        event_type="RINGING",
        payload="{}",
    )

    assert first.id == second.id
    assert call.status == CallStatus.RINGING


def test_answered_event_connects_call(db):
    call, agent, borrower = create_call(db)

    process_provider_event(
        db,
        event_id="event-answered",
        provider_call_id="provider-call-1",
        event_type="ANSWERED",
        payload="{}",
    )

    assert call.status == CallStatus.CONNECTED
    assert agent.status == AgentStatus.ON_CALL
    assert borrower.status == BorrowerStatus.IN_CALL


def test_completed_event_finishes_call(db):
    call, agent, borrower = create_call(db)

    process_provider_event(
        db,
        event_id="event-completed",
        provider_call_id="provider-call-1",
        event_type="COMPLETED",
        payload="{}",
    )

    assert call.status == CallStatus.COMPLETED
    assert agent.status == AgentStatus.WRAP_UP
    assert borrower.status == BorrowerStatus.COMPLETED


def test_failed_event_releases_resources(db):
    call, agent, borrower = create_call(db)

    process_provider_event(
        db,
        event_id="event-failed",
        provider_call_id="provider-call-1",
        event_type="FAILED",
        payload="{}",
    )

    assert call.status == CallStatus.FAILED
    assert agent.status == AgentStatus.AVAILABLE
    assert borrower.status == BorrowerStatus.AVAILABLE