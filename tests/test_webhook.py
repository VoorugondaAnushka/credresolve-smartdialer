from app.database import SessionLocal
from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    CallStatus,
    ProviderEventStatus,
)
from app.services.allocation import allocate_call
from app.services.dialing import dial_call
from app.services.webhook import process_provider_event


def create_dialing_call(db, key, phone):
    agent = Agent(
        name="Webhook Agent",
        status=AgentStatus.AVAILABLE,
        active=True,
    )

    borrower = Borrower(
        name="Webhook Borrower",
        phone_number=phone,
        status=BorrowerStatus.AVAILABLE,
        active=True,
    )

    db.add_all([agent, borrower])
    db.flush()

    call = allocate_call(db, key)
    dial_call(db, call)

    return call, agent, borrower


def test_ringing_event_updates_call():
    with SessionLocal.begin() as db:
        call, _, _ = create_dialing_call(
            db,
            "webhook-001",
            "5555000001",
        )

        event = process_provider_event(
            db,
            "event-001",
            call.provider_call_id,
            "ringing",
            '{"event":"ringing"}',
        )

        assert event.status == ProviderEventStatus.PROCESSED
        assert call.status == CallStatus.RINGING


def test_answered_event_connects_call():
    with SessionLocal.begin() as db:
        call, agent, borrower = create_dialing_call(
            db,
            "webhook-002",
            "5555000002",
        )

        process_provider_event(
            db,
            "event-002",
            call.provider_call_id,
            "ringing",
            '{"event":"ringing"}',
        )

        process_provider_event(
            db,
            "event-003",
            call.provider_call_id,
            "answered",
            '{"event":"answered"}',
        )

        assert call.status == CallStatus.CONNECTED
        assert agent.status == AgentStatus.ON_CALL
        assert borrower.status == BorrowerStatus.IN_CALL


def test_completed_event_finishes_call():
    with SessionLocal.begin() as db:
        call, agent, borrower = create_dialing_call(
            db,
            "webhook-003",
            "5555000003",
        )

        process_provider_event(
            db,
            "event-004",
            call.provider_call_id,
            "ringing",
            '{"event":"ringing"}',
        )

        process_provider_event(
            db,
            "event-005",
            call.provider_call_id,
            "answered",
            '{"event":"answered"}',
        )

        process_provider_event(
            db,
            "event-006",
            call.provider_call_id,
            "completed",
            '{"event":"completed"}',
        )

        assert call.status == CallStatus.COMPLETED
        assert agent.status == AgentStatus.WRAP_UP
        assert borrower.status == BorrowerStatus.COMPLETED


def test_failed_event_releases_resources():
    with SessionLocal.begin() as db:
        call, agent, borrower = create_dialing_call(
            db,
            "webhook-004",
            "5555000004",
        )

        process_provider_event(
            db,
            "event-007",
            call.provider_call_id,
            "failed",
            '{"event":"failed"}',
        )

        assert call.status == CallStatus.FAILED
        assert agent.status == AgentStatus.AVAILABLE
        assert borrower.status == BorrowerStatus.AVAILABLE


def test_duplicate_event_is_idempotent():
    with SessionLocal.begin() as db:
        call, _, _ = create_dialing_call(
            db,
            "webhook-005",
            "5555000005",
        )

        first = process_provider_event(
            db,
            "event-008",
            call.provider_call_id,
            "ringing",
            '{"event":"ringing"}',
        )

        second = process_provider_event(
            db,
            "event-008",
            call.provider_call_id,
            "ringing",
            '{"event":"ringing"}',
        )

        assert first.id == second.id
