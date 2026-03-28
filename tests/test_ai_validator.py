from services.decision.validator import validate_or_fail_closed


def test_validate_or_fail_closed_accepts_valid_payload():
    ok, payload = validate_or_fail_closed(
        {
            "score_entry": 72.5,
            "score_regime": 61.0,
            "risk_multiplier": 0.5,
            "action_hint": "ALLOW",
            "reason_codes": ["crt_valid", "session_ok"],
        }
    )
    assert ok is True
    assert payload["action_hint"] == "ALLOW"


def test_validate_or_fail_closed_blocks_missing_field():
    ok, payload = validate_or_fail_closed(
        {
            "score_entry": 72.5,
            "score_regime": 61.0,
            "risk_multiplier": 0.5,
            "action_hint": "ALLOW",
        }
    )
    assert ok is False
    assert payload["action_hint"] == "BLOCK"
    assert payload["reason_codes"] == ["invalid_ai_output_schema"]


def test_validate_or_fail_closed_blocks_wrong_type():
    ok, payload = validate_or_fail_closed(
        {
            "score_entry": "high",
            "score_regime": 61.0,
            "risk_multiplier": 0.5,
            "action_hint": "ALLOW",
            "reason_codes": ["x"],
        }
    )
    assert ok is False
    assert payload["action_hint"] == "BLOCK"


def test_validate_or_fail_closed_blocks_out_of_range():
    ok, payload = validate_or_fail_closed(
        {
            "score_entry": 120.0,
            "score_regime": 61.0,
            "risk_multiplier": 0.5,
            "action_hint": "ALLOW",
            "reason_codes": ["x"],
        }
    )
    assert ok is False
    assert payload["action_hint"] == "BLOCK"
