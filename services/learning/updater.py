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
    if not major.isdigit() or not minor.isdigit():
        raise ValueError("invalid_version_format")
    return PolicySnapshot(version=f"{major}.{int(minor)+1}", confidence_threshold=new_value)
