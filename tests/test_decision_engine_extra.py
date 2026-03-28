from services.api.contracts import Candle, SignalEvent, WickBodyMetrics
from services.decision.engine import build_reject, hard_filter


def _event() -> SignalEvent:
    return SignalEvent(
        event_id="evt-1",
        symbol="XAUUSD",
        timeframe="M15",
        bar_time_utc="2026-03-28T00:00:00Z",
        range_candle=Candle(open=1, high=2, low=0.5, close=1.5),
        ts_candle=Candle(open=1, high=2, low=0.5, close=1.5),
        entry_ref_candle=Candle(open=1, high=2, low=0.5, close=1.5),
        wick_body_metrics=WickBodyMetrics(body=1.0, upper_wick=0.2, lower_wick=0.3),
        spread=12.0,
        session_label="LONDON",
        broker_timestamp="2026-03-28T00:00:00Z",
    )


def test_hard_filter_rejects_unknown_session():
    ok, reason = hard_filter(spread=10.0, session_label="MARS")
    assert ok is False
    assert reason == "invalid_session"


def test_hard_filter_accepts_valid_spread_and_session():
    ok, reason = hard_filter(spread=10.0, session_label="LONDON")
    assert ok is True
    assert reason == "ok"


def test_build_reject_sets_setup_quality_and_propagates_reason():
    packet = build_reject(_event(), "spread_too_high")
    assert packet.setup_quality == "Reject"
    assert packet.invalidation_rule == "spread_too_high"
    assert packet.risk_note == "spread_too_high"
