from services.decision.policy import normalize_mode


def parse_mode(value: str) -> str:
    return normalize_mode(value)


def format_runtime_alert(status: str) -> str:
    return f"runtime_alert status={status}"
