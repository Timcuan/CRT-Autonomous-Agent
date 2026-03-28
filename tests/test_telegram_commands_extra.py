import pytest

from services.control.telegram_bot import parse_mode


@pytest.mark.parametrize(
    ("input_value", "expected"),
    [
        (" SAFE ", "safe"),
        ("Normal", "normal"),
        ("AGGRESSIVE", "aggressive"),
    ],
)
def test_parse_mode_normalizes_valid_inputs(input_value, expected):
    assert parse_mode(input_value) == expected


@pytest.mark.parametrize("input_value", ["", "fast", "agressive"])
def test_parse_mode_rejects_invalid_inputs(input_value):
    with pytest.raises(ValueError, match="invalid_mode"):
        parse_mode(input_value)
