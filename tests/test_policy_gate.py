import pytest
from typer.testing import CliRunner

from services.control.cli import app
from services.control.telegram_bot import parse_mode
from services.decision.policy import apply_policy_gate, record_mode_override


def _ai_payload() -> dict:
    return {
        "score_entry": 75.0,
        "score_regime": 80.0,
        "risk_multiplier": 0.9,
        "action_hint": "ALLOW",
    }


@pytest.mark.parametrize(
    ("mode", "expected_cap"),
    [("safe", 0.5), ("normal", 1.0), ("aggressive", 1.0)],
)
def test_policy_gate_applies_mode_caps(mode: str, expected_cap: float):
    result = apply_policy_gate(_ai_payload(), mode)
    assert result["policy_mode"] == mode
    assert result["policy_risk_multiplier_cap"] == expected_cap
    assert result["applied_risk_multiplier"] <= expected_cap


def test_policy_gate_blocks_on_threshold_violation():
    result = apply_policy_gate(
        {
            "score_entry": 10.0,
            "score_regime": 10.0,
            "risk_multiplier": 1.0,
            "action_hint": "ALLOW",
        },
        "normal",
    )
    assert result["final_action"] == "BLOCK"
    assert result["policy_reason"] == "policy_threshold"


def test_record_mode_override_writes_audit_log():
    audit_log: list[dict] = []
    entry = record_mode_override("safe", source="telegram", audit_log=audit_log, actor="tim")
    assert entry["event"] == "policy_mode_override"
    assert entry["mode"] == "safe"
    assert audit_log and audit_log[0]["source"] == "telegram"


def test_telegram_parse_mode_uses_shared_policy_normalization():
    assert parse_mode(" SAFE ") == "safe"


def test_cli_mode_command_uses_policy_normalization():
    runner = CliRunner()
    result = runner.invoke(app, ["mode", "Normal"])
    assert result.exit_code == 0
    assert "mode=normal" in result.output
