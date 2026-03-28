import pytest

from services.api.contracts import SignalEvent
from services.decision.features import FEATURE_KEYS, build_feature_snapshot


def _payload(symbol: str, timeframe: str, session_label: str) -> dict:
    return {
        "event_id": f"evt-{symbol}-{timeframe}",
        "symbol": symbol,
        "timeframe": timeframe,
        "bar_time_utc": "2026-03-28T00:00:00Z",
        "range_candle": {"open": 100.0, "high": 112.0, "low": 96.0, "close": 106.0},
        "ts_candle": {"open": 106.0, "high": 114.0, "low": 95.0, "close": 103.0},
        "entry_ref_candle": {"open": 103.0, "high": 105.0, "low": 101.0, "close": 104.0},
        "wick_body_metrics": {"body": 3.0, "upper_wick": 8.0, "lower_wick": 8.0},
        "spread": 1.2,
        "session_label": session_label,
        "broker_timestamp": "2026-03-28T00:00:01Z",
    }


@pytest.mark.parametrize(
    ("symbol", "timeframe", "session_label"),
    [
        ("XAUUSD", "M15", "LONDON"),
        ("BTCUSD", "H1", "NY"),
        ("EURUSD", "H4", "LONDON_NY"),
    ],
)
def test_feature_builder_has_stable_keys_for_multiple_variants(symbol: str, timeframe: str, session_label: str):
    event = SignalEvent.model_validate(_payload(symbol, timeframe, session_label))
    features = build_feature_snapshot(event)
    assert tuple(features.keys()) == FEATURE_KEYS


def test_feature_builder_is_deterministic_for_same_input():
    event = SignalEvent.model_validate(_payload("XAUUSD", "M15", "LONDON"))
    first = build_feature_snapshot(event)
    second = build_feature_snapshot(event)
    assert first == second


def test_feature_builder_core_values_are_computed_correctly():
    event = SignalEvent.model_validate(_payload("EURUSD", "H4", "LONDON_NY"))
    features = build_feature_snapshot(event)
    assert features["timeframe_minutes"] == 240
    assert features["range_size"] == 16.0
    assert features["range_body"] == 6.0
    assert features["range_body_pct"] == 0.375
    assert features["ts_sweeps_range_low"] is True
    assert features["ts_sweeps_range_high"] is True
    assert features["is_session_london_ny"] is True
