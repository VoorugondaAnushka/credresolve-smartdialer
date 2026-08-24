from app.database import SessionLocal
from app.models import (
    Agent,
    AgentStatus,
    Borrower,
    BorrowerStatus,
    Call,
    CallStatus,
)
from app.services.allocation import allocate_call
from app.services.dialing import dial_call


def test_dial_call_initiates_provider_call():
    with SessionLocal.begin() as db:
        agent = Agent(
            name="Dial Agent",
            status=AgentStatus.AVAILABLE,
            active=True,
        )

        borrower = Borrower(
            name="Dial Borrower",
            phone_number="5553000001",
            status=BorrowerStatus.AVAILABLE,
            active=True,
        )

        db.add_all([agent, borrower])
        db.flush()

        call = allocate_call(
            db,
            "dial-test-001",
        )

        assert call is not None

        dialed = dial_call(db, call)

        assert dialed.status == CallStatus.DIALING
        assert dialed.provider_call_id == "fast-5553000001"
