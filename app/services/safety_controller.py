from sqlalchemy.orm import Session

from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
)


def can_allocate_call(
    db: Session,
    agent: Agent,
    borrower: Borrower,
) -> bool:
    """
    Check whether an agent and borrower are safe to allocate
    to a new call.

    Returns True when both resources are active and available.
    """

    if not agent.active:
        return False

    if not borrower.active:
        return False

    if agent.status != AgentStatus.AVAILABLE:
        return False

    if borrower.status != BorrowerStatus.AVAILABLE:
        return False

    return True
