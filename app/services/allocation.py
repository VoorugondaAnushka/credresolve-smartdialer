from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
)
from app.services.safety_controller import can_allocate_call
from tests.conftest import db

def allocate_call(
    db: Session,
    idempotency_key: str,
) -> Call | None:
    """
    Atomically allocate one borrower and one agent.

    Returns a newly created Call, or None when no allocation
    is currently possible.
    """

    existing_call = db.execute(
        select(Call).where(
            Call.idempotency_key == idempotency_key
        )
    ).scalar_one_or_none()

    if existing_call is not None:
        return existing_call

    agent = db.execute(
        select(Agent)
        .where(
            Agent.status == AgentStatus.AVAILABLE,
            Agent.active.is_(True),
        )
        .order_by(Agent.id)
        .with_for_update(skip_locked=True)
        .limit(1)
    ).scalar_one_or_none()

    if agent is None:
        return None

    borrower = db.execute(
        select(Borrower)
        .where(
            Borrower.status == BorrowerStatus.AVAILABLE,
            Borrower.active.is_(True),
        )
        .order_by(Borrower.id)
        .with_for_update(skip_locked=True)
        .limit(1)
    ).scalar_one_or_none()

    if borrower is None:
        return None

    if not can_allocate_call(db, agent, borrower):
        return None

    agent.status = AgentStatus.RESERVED
    borrower.status = BorrowerStatus.RESERVED

    call = Call(
        borrower_id=borrower.id,
        agent_id=agent.id,
        status=CallStatus.RESERVED,
        attempt_number=1,
        idempotency_key=idempotency_key,
    )

    db.add(call)
    db.flush()

    return call