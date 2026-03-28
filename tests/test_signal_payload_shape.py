import json


def test_sample_payload_has_required_keys():
    sample = {
        "event_id": "evt-1",
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "bar_time_utc": "2026-03-28T00:00:00Z",
        "range_candle": {"open": 1, "high": 2, "low": 0.5, "close": 1.5},
        "ts_candle": {"open": 1.5, "high": 2.1, "low": 0.8, "close": 1.7},
        "entry_ref_candle": {"open": 1.7, "high": 1.9, "low": 1.4, "close": 1.6},
        "wick_body_metrics": {"body": 0.2, "upper_wick": 0.4, "lower_wick": 0.7},
        "spread": 8.0,
        "session_label": "LONDON_NY",
        "broker_timestamp": "2026-03-28T00:00:01Z",
    }
    required = ["event_id", "symbol", "timeframe", "range_candle", "ts_candle"]
    for k in required:
        assert k in sample
