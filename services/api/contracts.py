from pydantic import BaseModel, ConfigDict, Field


class Candle(BaseModel):
    open: float
    high: float
    low: float
    close: float


class WickBodyMetrics(BaseModel):
    body: float
    upper_wick: float
    lower_wick: float


class SignalEvent(BaseModel):
    event_id: str
    symbol: str
    timeframe: str
    bar_time_utc: str
    range_candle: Candle
    ts_candle: Candle
    entry_ref_candle: Candle
    wick_body_metrics: WickBodyMetrics
    spread: float
    session_label: str
    broker_timestamp: str


class DecisionPacket(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    decision_id: str
    event_id: str
    direction_bias: str
    confidence_score: float = Field(ge=0, le=100)
    crt_validity_score: float
    po3_score: float
    volatility_score: float
    news_score: float
    setup_quality: str
    entry_plan: dict
    invalidation_rule: str
    risk_note: str
    reasoning_summary: str
    model_trace: dict


class OutcomeLabel(BaseModel):
    decision_id: str
    horizon_candles: int
    hit_tp: bool
    hit_sl: bool
    mfe: float
    mae: float
    label: str
    error_type: str
