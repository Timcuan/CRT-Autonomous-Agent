from services.decision.policy import normalize_mode


def parse_mode(value: str) -> str:
    return normalize_mode(value)
