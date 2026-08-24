import pytest

from app.database import SessionLocal
from app.models import Agent, AgentStatus
from app.services.agent_state import finish_wrap_up


def test_finish_wrap_up_makes_agent_available():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Wrap Agent",
            status=AgentStatus.WRAP_UP,
            active=True,
        )

        db.add(agent)
        db.flush()

        result = finish_wrap_up(db, agent)

        assert result.status == AgentStatus.AVAILABLE


def test_finish_wrap_up_rejects_non_wrap_up_agent():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Available Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        db.add(agent)
        db.flush()

        with pytest.raises(ValueError):
            finish_wrap_up(db, agent)
