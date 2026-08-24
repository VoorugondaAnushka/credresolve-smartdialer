from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.allocation import allocate_call
from app.services.dialing import dial_call
from app.services.webhook import process_provider_event


app = FastAPI(
    title="SmartDialer",
    description="Smart Dialer prototype for collection agents",
    version="1.0.0",
)


class AllocateCallRequest(BaseModel):
    idempotency_key: str


class ProviderWebhookRequest(BaseModel):
    event_id: str
    provider_call_id: str
    event_type: str
    payload: str


@app.get("/")
def root():
    return {
        "message": "SmartDialer API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/calls/allocate")
def allocate_call_endpoint(
    request: AllocateCallRequest,
    db: Session = Depends(get_db),
):
    call = allocate_call(
        db,
        request.idempotency_key,
    )

    if call is None:
        return {
            "status": "unavailable",
            "call_id": None,
        }

    return {
        "status": "reserved",
        "call_id": call.id,
        "agent_id": call.agent_id,
        "borrower_id": call.borrower_id,
        "idempotency_key": call.idempotency_key,
    }


@app.post("/calls/{call_id}/dial")
def dial_call_endpoint(
    call_id: int,
    db: Session = Depends(get_db),
):
    from app.models import Call

    call = db.get(Call, call_id)

    if call is None:
        return {
            "detail": "Call not found"
        }

    call = dial_call(db, call)

    return {
        "status": call.status.value,
        "call_id": call.id,
        "provider_call_id": call.provider_call_id,
        "agent_id": call.agent_id,
        "borrower_id": call.borrower_id,
    }


@app.post("/webhooks/provider")
def provider_webhook_endpoint(
    request: ProviderWebhookRequest,
    db: Session = Depends(get_db),
):
    event = process_provider_event(
        db=db,
        event_id=request.event_id,
        provider_call_id=request.provider_call_id,
        event_type=request.event_type,
        payload=request.payload,
    )

    return {
        "status": event.status.value,
        "event_id": event.event_id,
        "provider_call_id": event.provider_call_id,
        "event_type": event.event_type,
    }
