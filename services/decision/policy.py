from datetime import datetime, timezone


POLICIES = {
    "safe": {
        "score_entry_min": 70.0,
        "score_regime_min": 70.0,
        "risk_multiplier_cap": 0.5,
    },
    "normal": {
        "score_entry_min": 60.0,
        "score_regime_min": 55.0,
        "risk_multiplier_cap": 1.0,
    },
    "aggressive": {
        "score_entry_min": 50.0,
        "score_regime_min": 45.0,
        "risk_multiplier_cap": 1.0,
    },
}


def normalize_mode(value: str) -> str:
    mode = value.strip().lower()
    if mode not in POLICIES:
        raise ValueError("invalid_mode")
    return mode


def get_policy(mode: str) -> dict:
    return POLICIES[normalize_mode(mode)].copy()


def apply_policy_gate(ai_output: dict, mode: str) -> dict:
    normalized_mode = normalize_mode(mode)
    policy = get_policy(normalized_mode)

    score_entry = float(ai_output.get("score_entry", 0.0))
    score_regime = float(ai_output.get("score_regime", 0.0))
    risk_multiplier = float(ai_output.get("risk_multiplier", 0.0))
    action_hint = str(ai_output.get("action_hint", "BLOCK"))

    if action_hint == "BLOCK":
        final_action = "BLOCK"
        applied_risk_multiplier = 0.0
        reason = "ai_block"
    elif score_entry < policy["score_entry_min"] or score_regime < policy["score_regime_min"]:
        final_action = "BLOCK"
        applied_risk_multiplier = 0.0
        reason = "policy_threshold"
    elif action_hint == "EXIT_EARLY":
        final_action = "EXIT_EARLY"
        applied_risk_multiplier = 0.0
        reason = "ai_exit_early"
    elif action_hint == "REDUCE_SIZE":
        final_action = "REDUCE_SIZE"
        applied_risk_multiplier = min(risk_multiplier, policy["risk_multiplier_cap"]) * 0.5
        reason = "ai_reduce_size"
    else:
        final_action = "ALLOW"
        applied_risk_multiplier = min(risk_multiplier, policy["risk_multiplier_cap"])
        reason = "policy_allow"

    return {
        "policy_mode": normalized_mode,
        "policy_threshold_entry": policy["score_entry_min"],
        "policy_threshold_regime": policy["score_regime_min"],
        "policy_risk_multiplier_cap": policy["risk_multiplier_cap"],
        "final_action": final_action,
        "applied_risk_multiplier": applied_risk_multiplier,
        "policy_reason": reason,
    }


def record_mode_override(
    mode: str,
    source: str,
    audit_log: list[dict],
    actor: str = "operator",
) -> dict:
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event": "policy_mode_override",
        "source": source,
        "actor": actor,
        "mode": normalize_mode(mode),
    }
    audit_log.append(entry)
    return entry
