from services.control.telegram_bot import parse_mode


def test_parse_mode_accepts_safe_normal_aggressive():
    assert parse_mode("safe") == "safe"
    assert parse_mode("normal") == "normal"
    assert parse_mode("aggressive") == "aggressive"
