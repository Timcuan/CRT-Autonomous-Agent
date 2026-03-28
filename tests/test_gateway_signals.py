from fastapi.testclient import TestClient

from services.api.main import app


def _valid_signal_payload(event_id: str = "evt-1") -> dict:
    return {
        "event_id": event_id,
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "bar_time_utc": "2026-03-28T00:00:00Z",
        "range_candle": {"open": 1, "high": 2, "low": 0.5, "close": 1.5},
        "ts_candle": {"open": 1, "high": 2, "low": 0.5, "close": 1.5},
        "entry_ref_candle": {"open": 1, "high": 2, "low": 0.5, "close": 1.5},
        "wick_body_metrics": {"body": 1, "upper_wick": 0.2, "lower_wick": 0.3},
        "spread": 0.1,
        "session_label": "London",
        "broker_timestamp": "2026-03-28T00:00:00Z",
    }


def test_signal_event_accepted():
    client = TestClient(app)
    res = client.post("/v1/signals", json=_valid_signal_payload())
    assert res.status_code == 200
    assert res.json() == {"accepted": True, "event_id": "evt-1"}


def test_signal_event_duplicate_rejected():
    client = TestClient(app)
    payload = _valid_signal_payload("evt-dup")

    first = client.post("/v1/signals", json=payload)
    second = client.post("/v1/signals", json=payload)

    assert first.status_code == 200
    assert first.json() == {"accepted": True, "event_id": "evt-dup"}
    assert second.status_code == 200
    assert second.json() == {"accepted": False, "reason": "duplicate"}


def test_signal_event_invalid_payload_returns_422():
    client = TestClient(app)
    res = client.post("/v1/signals", json={"event_id": "evt-bad"})
    assert res.status_code == 422
