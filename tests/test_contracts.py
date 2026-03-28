from pydantic import ValidationError
from services.api.contracts import SignalEvent


def test_signal_event_requires_core_fields():
    payload = {
        "event_id": "evt-1",
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "bar_time_utc": "2026-03-28T00:00:00Z",
    }
    try:
        SignalEvent.model_validate(payload)
    except ValidationError:
        return
    assert False, "SignalEvent should fail when OHLC blocks are missing"
