from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class AIScorerOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    score_entry: float = Field(ge=0, le=100)
    score_regime: float = Field(ge=0, le=100)
    risk_multiplier: float = Field(ge=0, le=1)
    action_hint: Literal["ALLOW", "BLOCK", "REDUCE_SIZE", "EXIT_EARLY"]
    reason_codes: list[str]


def fail_closed_decision(reason_code: str = "invalid_ai_output_schema") -> dict:
    return {
        "score_entry": 0.0,
        "score_regime": 0.0,
        "risk_multiplier": 0.0,
        "action_hint": "BLOCK",
        "reason_codes": [reason_code],
    }


def validate_ai_output(raw: dict) -> AIScorerOutput:
    return AIScorerOutput.model_validate(raw)


def validate_or_fail_closed(raw: dict) -> tuple[bool, dict]:
    try:
        valid = validate_ai_output(raw)
        return True, valid.model_dump()
    except ValidationError:
        return False, fail_closed_decision()
