from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    Call,
    CallStatus,
)
from app.providers.base import TelecomProvider
from app.providers.mock import FastMockProvider


def dial_call(
    db: Session,
    call: Call,
    provider: TelecomProvider | None = None,
) -> Call:
    """
    Initiate a reserved call through the telecom provider.
    """

    if call.status != CallStatus.RESERVED:
        raise ValueError(
            f"Cannot dial call in status {call.status}"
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

    provider = provider or FastMockProvider()

    result = provider.initiate_call(
        borrower.phone_number
    )

    call.provider_call_id = result.provider_call_id
    call.status = CallStatus.DIALING

    db.flush()

    return call
