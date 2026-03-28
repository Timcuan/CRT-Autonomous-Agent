from dataclasses import dataclass


@dataclass
class PolicySnapshot:
    version: str
    confidence_threshold: float


def bump_policy(current: PolicySnapshot, delta: float) -> PolicySnapshot:
    new_value = max(0.0, min(100.0, current.confidence_threshold + delta))
    major, minor = current.version.split(".")
    return PolicySnapshot(version=f"{major}.{int(minor)+1}", confidence_threshold=new_value)
