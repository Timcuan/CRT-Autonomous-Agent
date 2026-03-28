from dataclasses import dataclass


@dataclass
class PolicySnapshot:
    version: str
    confidence_threshold: float


def bump_policy(current: PolicySnapshot, delta: float) -> PolicySnapshot:
    new_value = max(0.0, min(100.0, current.confidence_threshold + delta))
    parts = current.version.split(".")
    if len(parts) != 2:
        raise ValueError("invalid_version_format")
    major, minor = parts
    try:
        int(minor)
    except ValueError as exc:
        raise ValueError("invalid_version_format") from exc
    return PolicySnapshot(version=f"{major}.{int(minor)+1}", confidence_threshold=new_value)
