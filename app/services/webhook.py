from sqlalchemy import select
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
from app.services.call_lifecycle import (
    complete_call,
    mark_call_connected,
    mark_call_ringing,
)


def process_provider_event(
    db: Session,
    event_id: str,
    provider_call_id: str,
    event_type: str,
    payload: str,
) -> ProviderEvent:
    """
    Process a provider event exactly once.

    Duplicate event IDs are treated as idempotent.
    """

    existing = db.execute(
        select(ProviderEvent).where(
            ProviderEvent.event_id == event_id
        )
    ).scalar_one_or_none()

    if existing is not None:
        return existing

    event = ProviderEvent(
        event_id=event_id,
        provider_call_id=provider_call_id,
        event_type=event_type,
        status=ProviderEventStatus.RECEIVED,
        payload=payload,
    )

    db.add(event)
    db.flush()

    call = db.execute(
        select(Call).where(
            Call.provider_call_id == provider_call_id
        )
    ).scalar_one_or_none()

    if call is None:
        event.status = ProviderEventStatus.FAILED
        db.flush()
        return event

    try:
        if event_type == "ringing":
            mark_call_ringing(db, call)

        elif event_type in {"answered", "connected"}:
            mark_call_connected(db, call)

        elif event_type == "completed":
            complete_call(db, call)

        elif event_type == "failed":
            agent = db.get(Agent, call.agent_id)
            borrower = db.get(Borrower, call.borrower_id)

            call.status = CallStatus.FAILED

            if agent is not None:
                agent.status = AgentStatus.AVAILABLE

            if borrower is not None:
                borrower.status = BorrowerStatus.AVAILABLE

            db.flush()

        event.status = ProviderEventStatus.PROCESSED

    except Exception:
        event.status = ProviderEventStatus.FAILED
        db.flush()
        raise

    return event
