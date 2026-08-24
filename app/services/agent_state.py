from sqlalchemy.orm import Session

from app.models import Agent, AgentStatus


def finish_wrap_up(
    db: Session,
    agent: Agent,
) -> Agent:
    """
    Move an agent from WRAP_UP back to AVAILABLE.
    """

    if agent.status != AgentStatus.WRAP_UP:
        raise ValueError(
            f"Cannot finish wrap-up from status {agent.status}"
        )

    if not agent.active:
        raise ValueError("Cannot activate an inactive agent")

    agent.status = AgentStatus.AVAILABLE

    db.flush()

    return agent
