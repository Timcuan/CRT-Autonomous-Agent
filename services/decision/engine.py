from services.api.contracts import DecisionPacket, SignalEvent


MAX_SPREAD = 20.0
VALID_SESSIONS = {"LONDON", "NY", "LONDON_NY", "ASIA"}


def hard_filter(spread: float, session_label: str) -> tuple[bool, str]:
    if spread > MAX_SPREAD:
        return False, "spread_too_high"
    if session_label not in VALID_SESSIONS:
        return False, "invalid_session"
    return True, "ok"


def build_reject(event: SignalEvent, reason: str) -> DecisionPacket:
    return DecisionPacket(
        decision_id=f"rej-{event.event_id}",
        event_id=event.event_id,
        direction_bias="neutral",
        confidence_score=0,
        crt_validity_score=0,
        po3_score=0,
        volatility_score=0,
        news_score=0,
        setup_quality="Reject",
        entry_plan={},
        invalidation_rule=reason,
        risk_note=reason,
        reasoning_summary="Rejected by hard filter",
        model_trace={"stage": "hard_filter"},
    )


def fuse_scores(crt: float, po3: float, volatility: float, news: float) -> float:
    base = 0.4 * crt + 0.2 * po3 + 0.2 * volatility + 0.2 * (100 - news)
    return max(0.0, min(100.0, base))
