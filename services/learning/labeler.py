def label_outcome(hit_tp: bool, hit_sl: bool, mfe: float, mae: float) -> tuple[str, str]:
    if hit_tp and not hit_sl:
        return "good", "none"
    if hit_sl and not hit_tp:
        return "bad", "stop_loss"
    if mae > mfe:
        return "bad", "late_entry"
    return "ambiguous", "mixed"
