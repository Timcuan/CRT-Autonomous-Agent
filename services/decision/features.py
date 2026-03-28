from services.api.contracts import SignalEvent

# Fixed output contract for BL-001 so downstream models receive stable keys.
FEATURE_KEYS = (
    "symbol",
    "timeframe",
    "timeframe_minutes",
    "session_label",
    "is_session_london",
    "is_session_ny",
    "is_session_london_ny",
    "spread",
    "range_size",
    "range_body",
    "range_body_pct",
    "range_mid",
    "ts_size",
    "ts_body",
    "ts_wick_upper",
    "ts_wick_lower",
    "ts_wick_total",
    "ts_wick_to_body_ratio",
    "ts_sweeps_range_low",
    "ts_sweeps_range_high",
    "ts_close_inside_range",
    "entry_close",
    "entry_distance_to_range_mid",
)

FEATURE_SCHEMA = {
    "symbol": "Trading symbol identifier",
    "timeframe": "Timeframe label from SignalEvent",
    "timeframe_minutes": "Normalized timeframe in minutes",
    "session_label": "Session label from SignalEvent",
    "is_session_london": "Boolean flag for London session",
    "is_session_ny": "Boolean flag for New York session",
    "is_session_london_ny": "Boolean flag for overlap session",
    "spread": "Spread value from SignalEvent",
    "range_size": "range_candle.high - range_candle.low",
    "range_body": "abs(range_candle.close - range_candle.open)",
    "range_body_pct": "range_body / range_size (0 if range_size == 0)",
    "range_mid": "Midpoint of range candle",
    "ts_size": "ts_candle.high - ts_candle.low",
    "ts_body": "abs(ts_candle.close - ts_candle.open)",
    "ts_wick_upper": "Upper wick size from wick_body_metrics",
    "ts_wick_lower": "Lower wick size from wick_body_metrics",
    "ts_wick_total": "ts_wick_upper + ts_wick_lower",
    "ts_wick_to_body_ratio": "ts_wick_total / ts body (0 if body == 0)",
    "ts_sweeps_range_low": "Whether ts_candle.low is below range_candle.low",
    "ts_sweeps_range_high": "Whether ts_candle.high is above range_candle.high",
    "ts_close_inside_range": "Whether ts_candle.close is inside range bounds",
    "entry_close": "entry_ref_candle.close",
    "entry_distance_to_range_mid": "Absolute distance from entry close to range midpoint",
}

_TIMEFRAME_TO_MINUTES = {
    "M15": 15,
    "H1": 60,
    "H4": 240,
    "D1": 1440,
    "W1": 10080,
    "MN1": 43200,
}


def build_feature_snapshot(event: SignalEvent) -> dict:
    range_size = event.range_candle.high - event.range_candle.low
    range_body = abs(event.range_candle.close - event.range_candle.open)
    range_body_pct = (range_body / range_size) if range_size > 0 else 0.0
    range_mid = (event.range_candle.high + event.range_candle.low) / 2.0

    ts_size = event.ts_candle.high - event.ts_candle.low
    ts_body = abs(event.ts_candle.close - event.ts_candle.open)
    ts_wick_upper = event.wick_body_metrics.upper_wick
    ts_wick_lower = event.wick_body_metrics.lower_wick
    ts_wick_total = ts_wick_upper + ts_wick_lower
    ts_wick_to_body_ratio = (ts_wick_total / ts_body) if ts_body > 0 else 0.0

    session = event.session_label.upper()

    return {
        "symbol": event.symbol,
        "timeframe": event.timeframe,
        "timeframe_minutes": _TIMEFRAME_TO_MINUTES.get(event.timeframe.upper(), 0),
        "session_label": event.session_label,
        "is_session_london": "LONDON" in session and "LONDON_NY" not in session,
        "is_session_ny": session == "NY",
        "is_session_london_ny": session == "LONDON_NY",
        "spread": event.spread,
        "range_size": range_size,
        "range_body": range_body,
        "range_body_pct": range_body_pct,
        "range_mid": range_mid,
        "ts_size": ts_size,
        "ts_body": ts_body,
        "ts_wick_upper": ts_wick_upper,
        "ts_wick_lower": ts_wick_lower,
        "ts_wick_total": ts_wick_total,
        "ts_wick_to_body_ratio": ts_wick_to_body_ratio,
        "ts_sweeps_range_low": event.ts_candle.low < event.range_candle.low,
        "ts_sweeps_range_high": event.ts_candle.high > event.range_candle.high,
        "ts_close_inside_range": event.range_candle.low <= event.ts_candle.close <= event.range_candle.high,
        "entry_close": event.entry_ref_candle.close,
        "entry_distance_to_range_mid": abs(event.entry_ref_candle.close - range_mid),
    }
