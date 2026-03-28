def volatility_score(atr_ratio: float) -> float:
    raw = atr_ratio * 50
    return max(0.0, min(100.0, raw))

