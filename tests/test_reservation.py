from app.database import Base, SessionLocal, engine
from app.models import Agent, AgentStatus
from app.services.reservation import reserve_agent


def setup_module():
    Base.metadata.create_all(bind=engine)


def test_reserve_available_agent():
    db = SessionLocal()

    try:
        agent = Agent(
            name="Test Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        db.add(agent)
        db.commit()
        db.refresh(agent)

        reserved = reserve_agent(db)

        assert reserved is not None
        assert reserved.id == agent.id
        assert reserved.status == AgentStatus.RESERVED

        db.rollback()

    finally:
        db.close()