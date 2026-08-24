import pytest

from app.database import engine, SessionLocal
from app.models import Base


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "TRUNCATE TABLE calls, provider_events, agents, borrowers "
            "RESTART IDENTITY CASCADE"
        )

    yield

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "TRUNCATE TABLE calls, provider_events, agents, borrowers "
            "RESTART IDENTITY CASCADE"
        )


@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
        session.commit()
    finally:
        session.close()