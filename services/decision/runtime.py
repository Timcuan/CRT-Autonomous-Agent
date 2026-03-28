from collections.abc import Callable

from services.decision.policy import apply_policy_gate
from services.decision.validator import fail_closed_decision, validate_or_fail_closed


def _compose_decision(ai_payload: dict, mode: str, system_status: str) -> dict:
    policy_result = apply_policy_gate(ai_payload, mode)
    return {
        **ai_payload,
        **policy_result,
        "system_status": system_status,
    }


def evaluate_runtime_decision(
    mode: str,
    ai_provider: Callable[[], dict],
    on_alert: Callable[[str], None] | None = None,
) -> dict:
    try:
        raw_output = ai_provider()
    except Exception:
        if on_alert is not None:
            on_alert("AI_DEGRADED")
        return _compose_decision(
            fail_closed_decision("ai_provider_failure"),
            mode,
            "AI_DEGRADED",
        )

    ok, validated = validate_or_fail_closed(raw_output)
    if not ok:
        if on_alert is not None:
            on_alert("AI_DEGRADED")
        return _compose_decision(validated, mode, "AI_DEGRADED")

    return _compose_decision(validated, mode, "OK")
