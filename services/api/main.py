import json

from fastapi import FastAPI, HTTPException
from services.api.contracts import SignalEvent
from services.api.idempotency import accept_event
from services.storage.db import insert_signal

app = FastAPI()


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/v1/signals")
def ingest_signal(payload: SignalEvent) -> dict:
    if not accept_event(payload.event_id):
        return {"accepted": False, "reason": "duplicate"}
    inserted = insert_signal("data/crt.db", payload.event_id, payload.model_dump_json())
    if not inserted:
        return {"accepted": False, "reason": "duplicate_db"}
    return {"accepted": True, "event_id": payload.event_id}
