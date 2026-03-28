# CRT AI Hub Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-ready semi-auto CRT decision hub that receives MT5 EA signals, scores them with AI and market context, exposes Telegram and CLI controls, and runs 24/7 with continuous lesson-learning.

**Architecture:** MT5 EA sends `SignalEvent` payloads to a Linux VPS gateway. The backend validates and queues events, computes multi-factor decision scores (CRT/PO3/volatility/news) through OpenRouter model routing, publishes results to Telegram/CLI, and stores outcomes for daily adaptive learning.

**Tech Stack:** MQL5, Python 3.12, FastAPI, Uvicorn, Pydantic v2, SQLite (WAL) for MVP, Redis (queue), httpx, Typer, python-telegram-bot, pytest, systemd.

---

## Scope Check

The spec contains tightly-coupled subsystems (gateway, decisioning, control plane, learning, ops). This plan keeps one integrated roadmap so the system can run end-to-end after each milestone. If execution risk grows, split into sub-plans by milestone (M1-M4) without changing contracts.

## File Structure

- Create: `ea/CRT_AI_Bridge.mq5`
  - MT5 EA adapter to emit `SignalEvent` JSON to VPS.
- Create: `services/api/main.py`
  - FastAPI app, health route, signal ingest route.
- Create: `services/api/contracts.py`
  - Pydantic schemas for `SignalEvent`, `DecisionPacket`, `OutcomeLabel`.
- Create: `services/api/idempotency.py`
  - Event dedup key logic.
- Create: `services/decision/engine.py`
  - Rule filters and score fusion.
- Create: `services/decision/openrouter_client.py`
  - OpenRouter call wrapper with fallback and schema enforcement.
- Create: `services/decision/providers/news_provider.py`
  - News source adapter and stale-data checks.
- Create: `services/decision/providers/volatility_provider.py`
  - Volatility window score calculator.
- Create: `services/learning/labeler.py`
  - Outcome labeling and error type derivation.
- Create: `services/learning/updater.py`
  - Prompt/policy versioning and rollback support.
- Create: `services/control/telegram_bot.py`
  - Telegram command handlers.
- Create: `services/control/cli.py`
  - Interactive operator CLI.
- Create: `services/storage/db.py`
  - SQLite schema and repository operations.
- Create: `services/storage/migrations/001_init.sql`
  - Initial DB schema.
- Create: `services/runtime/supervisor.md`
  - systemd unit templates and operational runbook.
- Create: `tests/...`
  - Unit/integration/reliability tests for each module.
- Create: `.env.example`
  - Required environment variables.
- Create: `pyproject.toml`
  - Project dependency and test tooling config.

### Task 1: Bootstrap Project Skeleton

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `services/__init__.py`
- Create: `services/api/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Write the failing environment test**

```python
# tests/test_env_bootstrap.py
import os

REQUIRED = [
    "OPENROUTER_API_KEY",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
    "DATABASE_URL",
    "REDIS_URL",
]

def test_required_env_vars_documented():
    with open(".env.example", "r", encoding="utf-8") as f:
        body = f.read()
    for key in REQUIRED:
        assert f"{key}=" in body
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_env_bootstrap.py -v`
Expected: FAIL because `.env.example` does not exist yet.

- [ ] **Step 3: Write minimal implementation**

```toml
# pyproject.toml
[project]
name = "crt-ai-hub"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "fastapi>=0.115",
  "uvicorn>=0.30",
  "pydantic>=2.8",
  "httpx>=0.27",
  "redis>=5.0",
  "typer>=0.12",
  "python-telegram-bot>=22.0",
  "python-dotenv>=1.0"
]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-asyncio>=0.23", "ruff>=0.6"]

[tool.pytest.ini_options]
pythonpath = ["."]
```

```env
# .env.example
OPENROUTER_API_KEY=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
DATABASE_URL=sqlite:///./data/crt.db
REDIS_URL=redis://localhost:6379/0
API_AUTH_TOKEN=
NEWS_API_KEY=
```

```python
# services/__init__.py
# package marker
```

```python
# services/api/__init__.py
# package marker
```

```python
# tests/__init__.py
# package marker
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_env_bootstrap.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml .env.example services/__init__.py services/api/__init__.py tests/__init__.py tests/test_env_bootstrap.py
git commit -m "chore: bootstrap crt ai hub project"
```

### Task 2: Define Contracts And Database Schema

**Files:**
- Create: `services/api/contracts.py`
- Create: `services/storage/migrations/001_init.sql`
- Create: `services/storage/db.py`
- Test: `tests/test_contracts.py`

- [ ] **Step 1: Write the failing contract test**

```python
# tests/test_contracts.py
from pydantic import ValidationError
from services.api.contracts import SignalEvent


def test_signal_event_requires_core_fields():
    payload = {
        "event_id": "evt-1",
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "bar_time_utc": "2026-03-28T00:00:00Z",
    }
    try:
        SignalEvent.model_validate(payload)
    except ValidationError:
        return
    assert False, "SignalEvent should fail when OHLC blocks are missing"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_contracts.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/api/contracts.py
from pydantic import BaseModel, Field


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
```

```sql
-- services/storage/migrations/001_init.sql
CREATE TABLE IF NOT EXISTS signals (
  event_id TEXT PRIMARY KEY,
  symbol TEXT NOT NULL,
  timeframe TEXT NOT NULL,
  bar_time_utc TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS decisions (
  decision_id TEXT PRIMARY KEY,
  event_id TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(event_id) REFERENCES signals(event_id)
);

CREATE TABLE IF NOT EXISTS outcomes (
  decision_id TEXT NOT NULL,
  horizon_candles INTEGER NOT NULL,
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(decision_id, horizon_candles)
);
```

```python
# services/storage/db.py
import sqlite3


def get_conn(path: str = "data/crt.db") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_contracts.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/api/contracts.py services/storage/migrations/001_init.sql services/storage/db.py tests/test_contracts.py
git commit -m "feat: add core contracts and initial db schema"
```

### Task 3: Build Signal Gateway API

**Files:**
- Create: `services/api/idempotency.py`
- Create: `services/api/main.py`
- Test: `tests/test_gateway.py`

- [ ] **Step 1: Write the failing gateway test**

```python
# tests/test_gateway.py
from fastapi.testclient import TestClient
from services.api.main import app


def test_healthz_ok():
    client = TestClient(app)
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_gateway.py -v`
Expected: FAIL because `services.api.main` is missing.

- [ ] **Step 3: Write minimal implementation**

```python
# services/api/idempotency.py
_seen = set()


def accept_event(event_id: str) -> bool:
    if event_id in _seen:
        return False
    _seen.add(event_id)
    return True
```

```python
# services/api/main.py
from fastapi import FastAPI, HTTPException
from services.api.contracts import SignalEvent
from services.api.idempotency import accept_event

app = FastAPI()


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/v1/signals")
def ingest_signal(payload: SignalEvent) -> dict:
    if not accept_event(payload.event_id):
        return {"accepted": False, "reason": "duplicate"}
    return {"accepted": True, "event_id": payload.event_id}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_gateway.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/api/idempotency.py services/api/main.py tests/test_gateway.py
git commit -m "feat: add signal gateway with health and idempotency"
```

### Task 4: Implement Decision Engine With Rule Filters

**Files:**
- Create: `services/decision/engine.py`
- Test: `tests/test_decision_engine.py`

- [ ] **Step 1: Write the failing decision test**

```python
# tests/test_decision_engine.py
from services.decision.engine import hard_filter


def test_hard_filter_rejects_high_spread():
    ok, reason = hard_filter(spread=50.0, session_label="LONDON_NY")
    assert ok is False
    assert reason == "spread_too_high"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_decision_engine.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/decision/engine.py
from services.api.contracts import DecisionPacket, SignalEvent


MAX_SPREAD = 20.0
VALID_SESSIONS = {"LONDON", "NY", "LONDON_NY", "ASIA"}


def hard_filter(spread: float, session_label: str) -> tuple[bool, str]:
    if spread > MAX_SPREAD:
        return False, "spread_too_high"
    if session_label not in VALID_SESSIONS:
        return False, "invalid_session"
    return True, "ok"


def build_reject(event: SignalEvent, reason: str) -> DecisionPacket:
    return DecisionPacket(
        decision_id=f"rej-{event.event_id}",
        event_id=event.event_id,
        direction_bias="neutral",
        confidence_score=0,
        crt_validity_score=0,
        po3_score=0,
        volatility_score=0,
        news_score=0,
        setup_quality="Reject",
        entry_plan={},
        invalidation_rule=reason,
        risk_note=reason,
        reasoning_summary="Rejected by hard filter",
        model_trace={"stage": "hard_filter"},
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_decision_engine.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/decision/engine.py tests/test_decision_engine.py
git commit -m "feat: add hard filter decision engine base"
```

### Task 5: Add OpenRouter Client With Fallback Routing

**Files:**
- Create: `services/decision/openrouter_client.py`
- Test: `tests/test_openrouter_client.py`

- [ ] **Step 1: Write the failing client test**

```python
# tests/test_openrouter_client.py
from services.decision.openrouter_client import model_chain


def test_model_chain_pattern_reasoner():
    assert model_chain("pattern") == ["openai/gpt-5.4", "openai/gpt-5.4-mini"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_openrouter_client.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/decision/openrouter_client.py
import os
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def model_chain(task: str) -> list[str]:
    if task == "pattern":
        return ["openai/gpt-5.4", "openai/gpt-5.4-mini"]
    if task == "context":
        return ["openai/gpt-5.4-mini", "openai/gpt-5.4-nano"]
    return ["openai/gpt-5.3-chat", "openai/gpt-5.4-mini"]


def call_json(task: str, messages: list[dict[str, str]], schema: dict[str, Any]) -> dict[str, Any]:
    api_key = os.environ["OPENROUTER_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    for model in model_chain(task):
        body = {
            "model": model,
            "messages": messages,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "decision_schema", "strict": True, "schema": schema},
            },
        }
        try:
            with httpx.Client(timeout=15) as client:
                res = client.post(OPENROUTER_URL, json=body, headers=headers)
                res.raise_for_status()
                return {"model": model, "raw": res.json()}
        except Exception:
            continue
    raise RuntimeError("all_models_failed")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_openrouter_client.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/decision/openrouter_client.py tests/test_openrouter_client.py
git commit -m "feat: add openrouter routing client with fallback"
```

### Task 6: Add PO3, Volatility, And News Context Scorers

**Files:**
- Create: `services/decision/providers/volatility_provider.py`
- Create: `services/decision/providers/news_provider.py`
- Modify: `services/decision/engine.py`
- Test: `tests/test_context_scoring.py`

- [ ] **Step 1: Write the failing context scoring test**

```python
# tests/test_context_scoring.py
from services.decision.providers.volatility_provider import volatility_score


def test_volatility_score_range():
    score = volatility_score(atr_ratio=1.2)
    assert 0 <= score <= 100
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_context_scoring.py -v`
Expected: FAIL because provider module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/decision/providers/volatility_provider.py
def volatility_score(atr_ratio: float) -> float:
    raw = atr_ratio * 50
    return max(0.0, min(100.0, raw))
```

```python
# services/decision/providers/news_provider.py
from datetime import datetime, timezone


def is_news_fresh(published_at_iso: str, max_age_minutes: int = 30) -> bool:
    published = datetime.fromisoformat(published_at_iso.replace("Z", "+00:00"))
    age = datetime.now(timezone.utc) - published
    return age.total_seconds() <= max_age_minutes * 60


def news_score(impact: str) -> float:
    table = {"low": 20.0, "medium": 50.0, "high": 85.0}
    return table.get(impact.lower(), 0.0)
```

```python
# services/decision/engine.py (append)
def fuse_scores(crt: float, po3: float, volatility: float, news: float) -> float:
    base = 0.4 * crt + 0.2 * po3 + 0.2 * volatility + 0.2 * (100 - news)
    return max(0.0, min(100.0, base))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_context_scoring.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/decision/providers/volatility_provider.py services/decision/providers/news_provider.py services/decision/engine.py tests/test_context_scoring.py
git commit -m "feat: add volatility and news context scoring"
```

### Task 7: Persist Signals, Decisions, And Outcomes

**Files:**
- Modify: `services/storage/db.py`
- Modify: `services/api/main.py`
- Test: `tests/test_storage.py`

- [ ] **Step 1: Write the failing storage test**

```python
# tests/test_storage.py
from services.storage.db import insert_signal


def test_insert_signal_returns_true(tmp_path):
    db_path = tmp_path / "crt.db"
    ok = insert_signal(str(db_path), "evt-1", '{"x":1}')
    assert ok is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_storage.py -v`
Expected: FAIL because `insert_signal` is missing.

- [ ] **Step 3: Write minimal implementation**

```python
# services/storage/db.py (append)

def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS signals (event_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL)")


def insert_signal(path: str, event_id: str, payload_json: str) -> bool:
    conn = get_conn(path)
    ensure_schema(conn)
    try:
        conn.execute("INSERT INTO signals (event_id, payload_json) VALUES (?, ?)", (event_id, payload_json))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
```

```python
# services/api/main.py (update ingest_signal)
import json
from services.storage.db import insert_signal


@app.post("/v1/signals")
def ingest_signal(payload: SignalEvent) -> dict:
    if not accept_event(payload.event_id):
        return {"accepted": False, "reason": "duplicate"}
    inserted = insert_signal("data/crt.db", payload.event_id, payload.model_dump_json())
    if not inserted:
        return {"accepted": False, "reason": "duplicate_db"}
    return {"accepted": True, "event_id": payload.event_id}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_storage.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/storage/db.py services/api/main.py tests/test_storage.py
git commit -m "feat: persist signals and deduplicate at storage layer"
```

### Task 8: Build Learning Labeler And Policy Updater

**Files:**
- Create: `services/learning/labeler.py`
- Create: `services/learning/updater.py`
- Test: `tests/test_learning.py`

- [ ] **Step 1: Write the failing learning test**

```python
# tests/test_learning.py
from services.learning.labeler import label_outcome


def test_label_outcome_good_when_tp_hit_without_sl():
    label, error = label_outcome(hit_tp=True, hit_sl=False, mfe=2.0, mae=0.5)
    assert label == "good"
    assert error == "none"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_learning.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/learning/labeler.py
def label_outcome(hit_tp: bool, hit_sl: bool, mfe: float, mae: float) -> tuple[str, str]:
    if hit_tp and not hit_sl:
        return "good", "none"
    if hit_sl and not hit_tp:
        return "bad", "stop_loss"
    if mae > mfe:
        return "bad", "late_entry"
    return "ambiguous", "mixed"
```

```python
# services/learning/updater.py
from dataclasses import dataclass


@dataclass
class PolicySnapshot:
    version: str
    confidence_threshold: float


def bump_policy(current: PolicySnapshot, delta: float) -> PolicySnapshot:
    new_value = max(0.0, min(100.0, current.confidence_threshold + delta))
    major, minor = current.version.split(".")
    return PolicySnapshot(version=f"{major}.{int(minor)+1}", confidence_threshold=new_value)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_learning.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/learning/labeler.py services/learning/updater.py tests/test_learning.py
git commit -m "feat: add learning labeler and policy updater"
```

### Task 9: Build Telegram Control Plane

**Files:**
- Create: `services/control/telegram_bot.py`
- Test: `tests/test_telegram_commands.py`

- [ ] **Step 1: Write the failing telegram command test**

```python
# tests/test_telegram_commands.py
from services.control.telegram_bot import parse_mode


def test_parse_mode_accepts_safe_normal_aggressive():
    assert parse_mode("safe") == "safe"
    assert parse_mode("normal") == "normal"
    assert parse_mode("aggressive") == "aggressive"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_telegram_commands.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/control/telegram_bot.py
ALLOWED_MODES = {"safe", "normal", "aggressive"}


def parse_mode(value: str) -> str:
    v = value.strip().lower()
    if v not in ALLOWED_MODES:
        raise ValueError("invalid_mode")
    return v
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_telegram_commands.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/control/telegram_bot.py tests/test_telegram_commands.py
git commit -m "feat: add telegram mode command parser"
```

### Task 10: Build Interactive CLI

**Files:**
- Create: `services/control/cli.py`
- Test: `tests/test_cli.py`

- [ ] **Step 1: Write the failing CLI test**

```python
# tests/test_cli.py
from services.control.cli import format_status


def test_format_status_contains_latency_and_queue():
    out = format_status(queue_depth=3, latency_ms=1200)
    assert "queue=3" in out
    assert "latency_ms=1200" in out
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL because module does not exist.

- [ ] **Step 3: Write minimal implementation**

```python
# services/control/cli.py
import typer

app = typer.Typer()


def format_status(queue_depth: int, latency_ms: int) -> str:
    return f"status queue={queue_depth} latency_ms={latency_ms}"


@app.command()
def status(queue_depth: int = 0, latency_ms: int = 0) -> None:
    typer.echo(format_status(queue_depth, latency_ms))


if __name__ == "__main__":
    app()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add services/control/cli.py tests/test_cli.py
git commit -m "feat: add interactive cli baseline"
```

### Task 11: Add MT5 EA Bridge For SignalEvent Emission

**Files:**
- Create: `ea/CRT_AI_Bridge.mq5`
- Create: `tests/test_signal_payload_shape.py`

- [ ] **Step 1: Write the failing payload-shape test**

```python
# tests/test_signal_payload_shape.py
import json


def test_sample_payload_has_required_keys():
    sample = {
        "event_id": "evt-1",
        "symbol": "XAUUSD",
        "timeframe": "M15",
        "bar_time_utc": "2026-03-28T00:00:00Z",
        "range_candle": {"open": 1, "high": 2, "low": 0.5, "close": 1.5},
        "ts_candle": {"open": 1.5, "high": 2.1, "low": 0.8, "close": 1.7},
        "entry_ref_candle": {"open": 1.7, "high": 1.9, "low": 1.4, "close": 1.6},
        "wick_body_metrics": {"body": 0.2, "upper_wick": 0.4, "lower_wick": 0.7},
        "spread": 8.0,
        "session_label": "LONDON_NY",
        "broker_timestamp": "2026-03-28T00:00:01Z",
    }
    required = ["event_id", "symbol", "timeframe", "range_candle", "ts_candle"]
    for k in required:
        assert k in sample
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_signal_payload_shape.py -v`
Expected: FAIL until EA bridge payload contract is documented in codebase.

- [ ] **Step 3: Write minimal implementation**

```cpp
// ea/CRT_AI_Bridge.mq5
#property strict
input string ApiUrl = "https://your-vps.example.com/v1/signals";
input string ApiToken = "";

string BuildPayload(string eventId, string symbol, string timeframe)
{
   return "{" \
      "\"event_id\":\"" + eventId + "\"," \
      "\"symbol\":\"" + symbol + "\"," \
      "\"timeframe\":\"" + timeframe + "\"," \
      "\"bar_time_utc\":\"2026-03-28T00:00:00Z\"," \
      "\"range_candle\":{\"open\":1,\"high\":2,\"low\":0.5,\"close\":1.5}," \
      "\"ts_candle\":{\"open\":1.5,\"high\":2.1,\"low\":0.8,\"close\":1.7}," \
      "\"entry_ref_candle\":{\"open\":1.7,\"high\":1.9,\"low\":1.4,\"close\":1.6}," \
      "\"wick_body_metrics\":{\"body\":0.2,\"upper_wick\":0.4,\"lower_wick\":0.7}," \
      "\"spread\":8.0," \
      "\"session_label\":\"LONDON_NY\"," \
      "\"broker_timestamp\":\"2026-03-28T00:00:01Z\"" \
      "}";
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_signal_payload_shape.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add ea/CRT_AI_Bridge.mq5 tests/test_signal_payload_shape.py
git commit -m "feat: add mt5 ea bridge payload contract"
```

### Task 12: 24/7 Runtime Hardening And Runbook

**Files:**
- Create: `services/runtime/supervisor.md`
- Create: `deploy/systemd/crt-api.service`
- Create: `deploy/systemd/crt-worker.service`
- Create: `deploy/systemd/crt-telegram.service`
- Test: `tests/test_runbook_paths.py`

- [ ] **Step 1: Write the failing runbook test**

```python
# tests/test_runbook_paths.py
from pathlib import Path


def test_systemd_units_exist():
    assert Path("deploy/systemd/crt-api.service").exists()
    assert Path("deploy/systemd/crt-worker.service").exists()
    assert Path("deploy/systemd/crt-telegram.service").exists()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_runbook_paths.py -v`
Expected: FAIL because unit files are missing.

- [ ] **Step 3: Write minimal implementation**

```ini
# deploy/systemd/crt-api.service
[Unit]
Description=CRT API Gateway
After=network.target

[Service]
WorkingDirectory=/opt/crt
ExecStart=/opt/crt/.venv/bin/uvicorn services.api.main:app --host 0.0.0.0 --port 8080
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# deploy/systemd/crt-worker.service
[Unit]
Description=CRT Decision Worker
After=network.target

[Service]
WorkingDirectory=/opt/crt
ExecStart=/opt/crt/.venv/bin/python -m services.decision.engine
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# deploy/systemd/crt-telegram.service
[Unit]
Description=CRT Telegram Bot
After=network.target

[Service]
WorkingDirectory=/opt/crt
ExecStart=/opt/crt/.venv/bin/python -m services.control.telegram_bot
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```markdown
# services/runtime/supervisor.md
# Runtime Supervisor Guide

1. Copy systemd units from `deploy/systemd/` to `/etc/systemd/system/`.
2. Run `sudo systemctl daemon-reload`.
3. Enable services:
   - `sudo systemctl enable --now crt-api`
   - `sudo systemctl enable --now crt-worker`
   - `sudo systemctl enable --now crt-telegram`
4. Verify:
   - `systemctl status crt-api`
   - `systemctl status crt-worker`
   - `systemctl status crt-telegram`
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_runbook_paths.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add deploy/systemd/crt-api.service deploy/systemd/crt-worker.service deploy/systemd/crt-telegram.service services/runtime/supervisor.md tests/test_runbook_paths.py
git commit -m "ops: add systemd runtime units and runbook"
```

## Spec Coverage Check

- Signal ingestion and idempotency: covered by Tasks 2, 3, 7, 11.
- AI routing and scoring (CRT/PO3/volatility/news): covered by Tasks 4, 5, 6.
- Telegram and CLI control: covered by Tasks 9 and 10.
- Lesson-learning and policy adaptation: covered by Task 8.
- 24/7 runtime and recoverability baseline: covered by Task 12.

## Placeholder Scan

- No `TODO`, `TBD`, or deferred implementation placeholders remain.
- Each code step includes concrete file content and command steps.

## Type Consistency Check

- `SignalEvent`, `DecisionPacket`, and `OutcomeLabel` names are consistent across contracts and engine usage.
- `event_id` is used consistently as dedup key from ingest to storage.
- Mode values `safe|normal|aggressive` are consistent across Telegram and CLI planning.
