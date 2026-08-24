from sqlalchemy import inspect

from app.database import Base, engine
from app.models import Agent, Borrower, Call, ProviderEvent


def test_agent_table_can_be_created():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    assert "agents" in tables


def test_borrower_table_can_be_created():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    assert "borrowers" in tables

def test_call_table_can_be_created():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    assert "calls" in tables

def test_provider_event_table_can_be_created():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    assert "provider_events" in tables