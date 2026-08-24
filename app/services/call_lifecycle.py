from datetime import datetime

from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
)


def start_call(
    db: Session,
    call: Call,
) -> Call:
    """
    Move a reserved call into dialing state.

    The assigned agent becomes ON_CALL and the borrower
    becomes IN_CALL.
    """

    if call.status != CallStatus.RESERVED:
        raise ValueError(
            f"Cannot start call in status {call.status}"
        )

    agent = db.get(Agent, call.agent_id)
    borrower = db.get(Borrower, call.borrower_id)

    if agent is None:
        raise ValueError("Assigned agent does not exist")

    if borrower is None:
        raise ValueError("Assigned borrower does not exist")

    if agent.status != AgentStatus.RESERVED:
        raise ValueError(
            f"Agent is not reserved: {agent.status}"
        )

    if borrower.status != BorrowerStatus.RESERVED:
        raise ValueError(
            f"Borrower is not reserved: {borrower.status}"
        )

    call.status = CallStatus.DIALING
    agent.status = AgentStatus.ON_CALL
    borrower.status = BorrowerStatus.IN_CALL

    db.flush()

    return call


def mark_call_ringing(
    db: Session,
    call: Call,
) -> Call:
    """
    Move a dialing call into ringing state.
    """

    if call.status != CallStatus.DIALING:
        raise ValueError(
            f"Cannot mark call ringing from status {call.status}"
        )

    call.status = CallStatus.RINGING

    db.flush()

    return call


def mark_call_connected(
    db: Session,
    call: Call,
) -> Call:
    """
    Move a ringing call into connected state.

    The assigned agent becomes ON_CALL and the borrower
    remains IN_CALL.
    """

    if call.status != CallStatus.RINGING:
        raise ValueError(
            f"Cannot connect call from status {call.status}"
        )

    agent = db.get(Agent, call.agent_id)
    borrower = db.get(Borrower, call.borrower_id)

    if agent is None:
        raise ValueError("Assigned agent does not exist")

    if borrower is None:
        raise ValueError("Assigned borrower does not exist")

    # A webhook can arrive after allocation but before the
    # agent state has been transitioned to ON_CALL.
    if agent.status == AgentStatus.RESERVED:
        agent.status = AgentStatus.ON_CALL

    if agent.status != AgentStatus.ON_CALL:
        raise ValueError(
            f"Agent is not available for connected call: {agent.status}"
        )

    if borrower.status == BorrowerStatus.RESERVED:
        borrower.status = BorrowerStatus.IN_CALL

    if borrower.status != BorrowerStatus.IN_CALL:
        raise ValueError(
            f"Borrower is not in call: {borrower.status}"
        )

    call.status = CallStatus.CONNECTED

    db.flush()

    return call


def complete_call(
    db: Session,
    call: Call,
) -> Call:
    """
    Complete a connected call.

    The agent moves to WRAP_UP.
    The borrower becomes COMPLETED.
    """

    if call.status != CallStatus.CONNECTED:
        raise ValueError(
            f"Cannot complete call from status {call.status}"
        )

    agent = db.get(Agent, call.agent_id)
    borrower = db.get(Borrower, call.borrower_id)

    if agent is None:
        raise ValueError("Assigned agent does not exist")

    if borrower is None:
        raise ValueError("Assigned borrower does not exist")

    call.status = CallStatus.COMPLETED

    agent.status = AgentStatus.WRAP_UP

    borrower.status = BorrowerStatus.COMPLETED
    borrower.last_contacted_at = datetime.utcnow()

    db.flush()

    return call


def fail_call(
    db: Session,
    call: Call,
) -> Call:
    """
    Mark a call as failed.

    The agent and borrower are released back to AVAILABLE
    so the borrower can be retried.
    """

    if call.status in {
        CallStatus.COMPLETED,
        CallStatus.CANCELLED,
        CallStatus.FAILED,
    }:
        raise ValueError(
            f"Cannot fail call from status {call.status}"
        )

    agent = db.get(Agent, call.agent_id)
    borrower = db.get(Borrower, call.borrower_id)

    if agent is None:
        raise ValueError("Assigned agent does not exist")

    if borrower is None:
        raise ValueError("Assigned borrower does not exist")

    call.status = CallStatus.FAILED

    agent.status = AgentStatus.AVAILABLE
    borrower.status = BorrowerStatus.AVAILABLE

    db.flush()

    return call