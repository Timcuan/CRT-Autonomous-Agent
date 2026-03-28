ALLOWED_MODES = {"safe", "normal", "aggressive"}


def parse_mode(value: str) -> str:
    v = value.strip().lower()
    if v not in ALLOWED_MODES:
        raise ValueError("invalid_mode")
    return v
