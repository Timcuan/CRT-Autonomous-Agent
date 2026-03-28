# CRT Semi-Auto Trading System Design (MQL5 + AI Hub)

## 1. Context And Goal

This design defines a semi-auto CRT trading system with:
- MT5 EA (MQL5) for multi-symbol and multi-timeframe CRT/TS signal detection.
- AI decision support through OpenRouter.
- 24/7 orchestration on Linux VPS.
- Operator control through Telegram bot and interactive CLI.
- Continuous lesson-learning loop to improve decision quality from errors.

Target setup confirmed:
- MT5 terminal on macOS.
- Core services on Linux VPS (24/7).
- Semi-auto mode (alert and recommendation first, no direct auto execution in v1).

## 2. Scope

### In Scope (MVP)
- CRT/TS detection events from EA across symbols/timeframes similar to reference repo behavior.
- Event-driven backend pipeline on VPS.
- AI-enriched decision packet combining:
  - CRT pattern understanding and setup probability.
  - PO3 context scoring.
  - Volatility-window scoring.
  - News-risk scoring.
- Telegram bot management commands.
- Interactive CLI monitoring and control.
- 24/7 reliability controls (watchdog, restart, health checks, alerting).
- Learning engine for prompt/policy/threshold improvement based on outcomes.

### Out of Scope (MVP)
- Fully automatic order placement in broker.
- Complex portfolio optimization and position netting.
- Multi-broker abstraction layer.

## 3. High-Level Architecture

Recommended approach: Event-Driven Hub.

Components:
1. MT5 EA (macOS)
- Detects CRT/TS pattern at closed-candle events.
- Sends structured signal payload to VPS gateway.

2. Signal Gateway (VPS)
- Receives `POST /v1/signals`.
- Validates schema and idempotency key.
- Queues events for async processing.

3. Decision Engine
- Applies rule-based hard filters.
- Calls AI services (OpenRouter) by task-specific model routing.
- Produces final `DecisionPacket`.

4. Learning Engine
- Observes decisions versus realized outcomes.
- Labels prediction quality.
- Updates lesson artifacts (prompt/policy thresholds/model routing strategy).

5. Control Plane
- Telegram bot for remote control and reporting.
- Interactive CLI dashboard for real-time monitoring and override actions.

6. Storage
- Operational DB for signals, decisions, outcomes, and audit logs.
- Optional spool files for failure safety.

7. Runtime Supervisor
- systemd-managed services with health probes and restart policies.

## 4. Event And Data Contracts

### 4.1 `SignalEvent` (EA -> Gateway)
Required fields:
- `event_id`
- `symbol`
- `timeframe`
- `bar_time_utc`
- `range_candle` (OHLC)
- `ts_candle` (OHLC)
- `entry_ref_candle` (OHLC)
- `wick_body_metrics`
- `spread`
- `session_label`
- `broker_timestamp`

### 4.2 `DecisionPacket` (Decision Engine -> Telegram/CLI/DB)
Required fields:
- `decision_id`
- `event_id`
- `direction_bias` (`bullish|bearish|neutral`)
- `confidence_score` (0-100)
- `crt_validity_score`
- `po3_score`
- `volatility_score`
- `news_score`
- `setup_quality` (`A|B|C|Reject`)
- `entry_plan` (suggested entry/SL/TP zone)
- `invalidation_rule`
- `risk_note`
- `reasoning_summary`
- `model_trace` (model ids, latency, token usage)

### 4.3 `OutcomeLabel` (Learning)
Required fields:
- `decision_id`
- `horizon_candles`
- `hit_tp`
- `hit_sl`
- `mfe`
- `mae`
- `label` (`good|bad|ambiguous`)
- `error_type` (examples: `late_entry`, `news_whipsaw`, `false_po3`)

## 5. AI Design And Model Routing (OpenRouter)

Principles:
- Task-specific model routing, not single-model-all.
- Strict JSON-schema outputs only.
- Fallback chain per task.
- Rule-based hard filters always run before AI.

### 5.1 Task Mapping
1. Pattern Reasoner (CRT/TS probability)
- Primary: `openai/gpt-5.4`
- Fallback: `openai/gpt-5.4-mini`
- Reasoning effort: `high`

2. Context Synthesizer (PO3 + volatility + news)
- Primary: `openai/gpt-5.4-mini`
- Fallback: `openai/gpt-5.4-nano`
- Reasoning effort: `medium`

3. Trader Assistant (Telegram/CLI narrative)
- Primary: `openai/gpt-5.3-chat`
- Fallback: `openai/gpt-5.4-mini`
- Reasoning effort: `low`

### 5.2 Guardrails
- If score disagreement is large (for example strong CRT but extreme news risk), downgrade to `Caution` or `Reject`.
- If required market data fields are missing, reject without AI call.
- If spread/session constraints fail, reject without AI call.

## 6. Lesson-Learning Loop

Goal: continuous improvement when the system makes errors.

Loop:
1. Store every decision snapshot with context.
2. Evaluate result after configured horizons.
3. Label error class.
4. Update adaptive artifacts:
- Prompt templates (clarify failure modes).
- Score thresholds (quality class boundaries).
- Model routing policy (promote/demote fallback usage by observed reliability).
5. Publish daily lesson summary to Telegram and CLI.

Safety constraints:
- Schema cannot change automatically.
- Any major policy jump requires manual approval mode.
- Keep rollback snapshots for prompt/policy versions.

## 7. Telegram Management

MVP commands:
- `/status` -> service health, queue depth, AI mode.
- `/last` -> latest signal and decision.
- `/signals <n>` -> latest N signals.
- `/pause` and `/resume` -> pipeline control.
- `/mode safe|normal|aggressive` -> policy mode.
- `/explain <decision_id>` -> detailed rationale.
- `/news <symbol>` -> short impact summary.
- `/learn` -> latest lesson-learning updates.

## 8. Interactive CLI

MVP CLI capabilities:
- Live dashboard stream for signal and decision packets.
- Commands:
  - `tail`
  - `inspect <decision_id>`
  - `replay <event_id>`
  - `override mode <safe|normal|aggressive>`
  - `pause`
  - `resume`
  - `stats --today`

Security baseline:
- Local auth token.
- Command audit logging.

## 9. 24/7 Operations

Runtime requirements:
- systemd units for each service.
- Health endpoints per service and aggregate health route.
- Auto-restart with backoff.
- Rotating logs and retention policy.
- Daily heartbeat message.
- Critical alerts for:
  - sustained high latency,
  - high fallback ratio,
  - learning pipeline failure,
  - DB connectivity failure.

## 10. Error Handling Strategy

1. Gateway
- Invalid payload: reject and log reason.
- Duplicate event: idempotent ignore.
- Queue failure: retry with exponential backoff.

2. AI calls
- Timeout/provider errors: fallback model chain.
- Invalid JSON: one strict repair retry, then fail-safe degrade.
- Full AI failure: mark `AI_DEGRADED`, notify operator.

3. Data persistence
- Write errors: retries and circuit breaker.
- DB unavailable: temporary spool file persistence.

## 11. Testing Strategy

1. Unit tests
- CRT validators.
- Score fusion and conflict resolution.
- Model routing and fallback behavior.
- Outcome labeler.

2. Integration tests
- SignalEvent -> DecisionPacket pipeline.
- OpenRouter mocked success/error/timeout cases.
- Telegram command integration.

3. Replay validation
- Historical event replay by volatility and news regime.

4. Reliability tests
- Process kill and auto-recovery.
- Network interruption.
- DB outage and spool replay.

## 12. Acceptance Criteria

MVP is accepted when:
1. Multi-symbol/timeframe SignalEvents are emitted without uncontrolled duplicates.
2. DecisionPacket median latency meets target operational range.
3. Telegram and CLI can monitor, pause/resume, and explain decisions.
4. Learning engine emits daily lesson updates and supports policy improvements with rollback.
5. Runtime remains stable under 24/7 supervision with automated recovery.

## 13. Milestones

M1 Core Pipeline
- EA event emission.
- Gateway, queue, decision skeleton.
- Telegram notify baseline.

M2 Intelligence Expansion
- Full scoring: CRT + PO3 + volatility + news.
- Structured explanation output.

M3 Learning And Hardening
- Outcome labeling.
- Prompt/policy adaptation loop.
- CLI full monitoring and control.

M4 Production Readiness
- Reliability hardening.
- Security and backup policies.
- Operational runbook and final tuning.

## 14. Key Risks And Mitigations

1. Cross-machine connectivity (MT5 macOS -> VPS)
- Mitigation: authenticated HTTPS endpoint, retry queue in EA adapter.

2. AI response variability
- Mitigation: strict schemas, deterministic post-validation, fallback routing.

3. News latency/quality mismatch
- Mitigation: source timestamp checks and stale-data rejection.

4. Drift from over-learning
- Mitigation: bounded policy updates and versioned rollback.

## 15. Implementation Boundary For Next Phase

Next phase is implementation planning only, based on this design.
No code implementation is included in this document.
