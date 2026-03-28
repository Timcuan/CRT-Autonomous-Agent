from services.control.telegram_bot import format_runtime_alert
from services.decision.runtime import evaluate_runtime_decision


def test_runtime_fallback_on_ai_provider_failure_emits_degraded_alert():
    alerts: list[str] = []

    def ai_provider() -> dict:
        raise RuntimeError("all_models_failed")

    decision = evaluate_runtime_decision(
        mode="normal",
        ai_provider=ai_provider,
        on_alert=lambda status: alerts.append(format_runtime_alert(status)),
    )

    assert decision["system_status"] == "AI_DEGRADED"
    assert decision["final_action"] == "BLOCK"
    assert decision["reason_codes"] == ["ai_provider_failure"]
    assert alerts == ["runtime_alert status=AI_DEGRADED"]


def test_runtime_fallback_on_invalid_ai_schema_emits_degraded_alert():
    alerts: list[str] = []

    decision = evaluate_runtime_decision(
        mode="normal",
        ai_provider=lambda: {
            "score_entry": "high",
            "score_regime": 61.0,
            "risk_multiplier": 0.7,
            "action_hint": "ALLOW",
            "reason_codes": ["x"],
        },
        on_alert=lambda status: alerts.append(format_runtime_alert(status)),
    )

    assert decision["system_status"] == "AI_DEGRADED"
    assert decision["final_action"] == "BLOCK"
    assert decision["reason_codes"] == ["invalid_ai_output_schema"]
    assert alerts == ["runtime_alert status=AI_DEGRADED"]


def test_runtime_valid_ai_path_keeps_status_ok_and_no_alert():
    alerts: list[str] = []

    decision = evaluate_runtime_decision(
        mode="normal",
        ai_provider=lambda: {
            "score_entry": 82.0,
            "score_regime": 77.0,
            "risk_multiplier": 0.8,
            "action_hint": "ALLOW",
            "reason_codes": ["crt_setup", "po3_bias"],
        },
        on_alert=lambda status: alerts.append(format_runtime_alert(status)),
    )

    assert decision["system_status"] == "OK"
    assert decision["final_action"] == "ALLOW"
    assert decision["policy_mode"] == "normal"
    assert alerts == []


def test_runtime_fallback_is_still_deterministic_under_safe_mode():
    decision = evaluate_runtime_decision(
        mode="safe",
        ai_provider=lambda: (_ for _ in ()).throw(RuntimeError("all_models_failed")),
    )

    assert decision["system_status"] == "AI_DEGRADED"
    assert decision["policy_mode"] == "safe"
    assert decision["policy_reason"] == "ai_block"
    assert decision["applied_risk_multiplier"] == 0.0
