from services.decision.engine import hard_filter


def test_hard_filter_rejects_high_spread():
    ok, reason = hard_filter(spread=50.0, session_label="LONDON_NY")
    assert ok is False
    assert reason == "spread_too_high"
