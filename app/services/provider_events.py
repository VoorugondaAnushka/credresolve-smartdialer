from datetime import datetime

from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
    ProviderEvent,
    ProviderEventStatus,
)


def process_provider_event(
    db: Session,
    *,
    event_id: str,
    provider_call_id: str,
    event_type: str,
    payload: str,
) -> ProviderEvent:
    """
    Process one provider event idempotently.

    Duplicate event_id values are ignored.
    """

    existing = (
        db.query(ProviderEvent)
        .filter(ProviderEvent.event_id == event_id)
        .first()
    )

    if existing is not None:
        return existing

    event = ProviderEvent(
        event_id=event_id,
        provider_call_id=provider_call_id,
        event_type=event_type,
        payload=payload,
        status=ProviderEventStatus.RECEIVED,
    )

    db.add(event)
    db.flush()

    call = (
        db.query(Call)
        .filter(Call.provider_call_id == provider_call_id)
        .first()
    )

    if call is None:
        event.status = ProviderEventStatus.FAILED
        event.processed_at = datetime.utcnow()
        db.flush()
        return event

    # Ignore events that cannot move an already-terminal call.
    if call.status in {
        CallStatus.COMPLETED,
        CallStatus.FAILED,
        CallStatus.CANCELLED,
    }:
        event.status = ProviderEventStatus.PROCESSED
        event.processed_at = datetime.utcnow()
        db.flush()
        return event

    if event_type == "RINGING":
        if call.status == CallStatus.DIALING:
            call.status = CallStatus.RINGING

    elif event_type == "ANSWERED":
        if call.status in {
            CallStatus.DIALING,
            CallStatus.RINGING,
        }:
            call.status = CallStatus.CONNECTED

            agent = db.get(Agent, call.agent_id)
            borrower = db.get(Borrower, call.borrower_id)

            if agent is not None:
                agent.status = AgentStatus.ON_CALL

            if borrower is not None:
                borrower.status = BorrowerStatus.IN_CALL

    elif event_type == "COMPLETED":
        call.status = CallStatus.COMPLETED

        agent = db.get(Agent, call.agent_id)
        borrower = db.get(Borrower, call.borrower_id)

        if agent is not None:
            agent.status = AgentStatus.WRAP_UP

        if borrower is not None:
            borrower.status = BorrowerStatus.COMPLETED
            borrower.last_contacted_at = datetime.utcnow()

    elif event_type == "FAILED":
        call.status = CallStatus.FAILED

        agent = db.get(Agent, call.agent_id)
        borrower = db.get(Borrower, call.borrower_id)

        if agent is not None:
            agent.status = AgentStatus.AVAILABLE

        if borrower is not None:
            borrower.status = BorrowerStatus.AVAILABLE

    event.status = ProviderEventStatus.PROCESSED
    event.processed_at = datetime.utcnow()

    db.flush()

    return event