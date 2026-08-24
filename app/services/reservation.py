from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Agent, AgentStatus


def reserve_agent(db: Session) -> Agent | None:
    """
    Atomically reserve one available agent.

    Returns the reserved Agent, or None if no agent is available.
    """

    stmt = (
        select(Agent)
        .where(
            Agent.status == AgentStatus.AVAILABLE,
            Agent.active.is_(True),
        )
        .order_by(Agent.id.desc())
        .with_for_update(skip_locked=True)
        .limit(1)
    )

    agent = db.execute(stmt).scalar_one_or_none()

    if agent is None:
        return None

    agent.status = AgentStatus.RESERVED

    db.flush()

    return agent