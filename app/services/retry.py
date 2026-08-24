from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
)


def retry_failed_call(
    db: Session,
    call: Call,
) -> Call:
    """
    Prepare a failed call for another dialing attempt.

    The existing call is moved back to RESERVED and its
    assigned agent and borrower are reserved again.
    """

    if call.status != CallStatus.FAILED:
        raise ValueError(
            f"Cannot retry call in status {call.status}"
        )

    agent = db.get(Agent, call.agent_id)
    borrower = db.get(Borrower, call.borrower_id)

    if agent is None:
        raise ValueError("Assigned agent does not exist")

    if borrower is None:
        raise ValueError("Assigned borrower does not exist")

    if not agent.active:
        raise ValueError("Assigned agent is inactive")

    if not borrower.active:
        raise ValueError("Assigned borrower is inactive")

    if agent.status != AgentStatus.AVAILABLE:
        raise ValueError(
            f"Agent is not available: {agent.status}"
        )

    if borrower.status != BorrowerStatus.AVAILABLE:
        raise ValueError(
            f"Borrower is not available: {borrower.status}"
        )

    call.attempt_number += 1
    call.status = CallStatus.RESERVED

    agent.status = AgentStatus.RESERVED
    borrower.status = BorrowerStatus.RESERVED

    db.flush()

    return call
