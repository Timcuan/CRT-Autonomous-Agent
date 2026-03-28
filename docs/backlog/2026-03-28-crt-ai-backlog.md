# CRT AI Integration Backlog (Prioritas Implementasi)

Date: 2026-03-28
Derived from: `docs/architecture/2026-03-28-crt-ai-integration-tdr.md`

## Prioritas Eksekusi

- P0: wajib untuk MVP production trial
- P1: penting untuk reliability dan quality improvement
- P2: peningkatan lanjutan setelah MVP stabil

## P0 - MVP Core

Rule MVP:
- AI dipakai sebagai **filter/context scorer**, bukan autonomous executor.
- Decision final tetap lewat deterministic policy gate.

### BL-001 Feature Builder (Signal -> Feature Snapshot)
Status: TODO
Priority: P0
Owner: Decision Engine

Deliverables:
- Modul `services/decision/features.py`
- Fungsi builder dari `SignalEvent` ke feature snapshot terstruktur
- Schema output fitur (numerik/boolean) terdokumentasi

Acceptance Criteria:
- Feature builder menghasilkan payload konsisten untuk semua `SignalEvent` valid
- Tidak ada key dinamis/non-deterministic
- Unit tests mencakup minimal 3 varian simbol/timeframe

### BL-002 Decision Schema Validator (Strict Gate)
Status: TODO
Priority: P0
Owner: Decision Engine

Deliverables:
- Validator schema untuk output AI scorer
- Fail-closed behavior jika output invalid

Acceptance Criteria:
- Output AI invalid otomatis ditolak dan dicatat reason code
- Tidak ada bypass ke risk engine tanpa schema valid
- Test: valid, missing field, wrong type, out-of-range

### BL-003 Policy Gate (safe/normal/aggressive)
Status: TODO
Priority: P0
Owner: Policy Layer

Deliverables:
- Mapping mode policy ke threshold score dan risk multiplier cap
- Integrasi mode dengan command parser Telegram/CLI existing

Acceptance Criteria:
- Mode mempengaruhi keputusan final secara deterministik
- Override mode tercatat di audit log
- Unit tests untuk ketiga mode

### BL-004 AI Degrade/Fallback Runtime Policy
Status: TODO
Priority: P0
Owner: OpenRouter + Decision Engine

Deliverables:
- Fallback decision rule saat AI timeout/error
- Status marker `AI_DEGRADED` di decision output

Acceptance Criteria:
- Saat semua model gagal, sistem tetap mengeluarkan keputusan baseline
- Alert status degrade muncul di control plane
- Integration test untuk 100% model failure

### BL-004A Filter-First Action Contract
Status: TODO
Priority: P0
Owner: Decision Engine

Deliverables:
- Enforce action set terbatas: `ALLOW|BLOCK|REDUCE_SIZE|EXIT_EARLY`
- Mapping action -> deterministic policy response

Acceptance Criteria:
- Tidak ada action di luar enum yang lolos ke risk engine
- `ALLOW` tanpa score valid tetap ditolak
- Test coverage untuk semua action

## P1 - Reliability & Observability

### BL-005 Decision Trace Logging
Status: TODO
Priority: P1
Owner: Storage

Deliverables:
- Persist `model_trace`, `reason_codes`, `policy_mode`, `latency_ms`
- Query helper untuk audit keputusan

Acceptance Criteria:
- Semua decision packet punya trace lengkap
- Bisa dilacak per `decision_id`

### BL-006 Outcome Label Pipeline Wiring
Status: TODO
Priority: P1
Owner: Learning Engine

Deliverables:
- Job evaluator horizon `N candles`
- Persist `OutcomeLabel`

Acceptance Criteria:
- Label keluar otomatis sesuai horizon
- Tidak overwrite label existing tanpa rule eksplisit

### BL-007 Telegram Runtime Commands (Operational)
Status: TODO
Priority: P1
Owner: Control Plane

Deliverables:
- `/status`, `/pause`, `/resume`, `/mode`, `/explain <decision_id>`, `/learn`

Acceptance Criteria:
- Semua command punya respons standar
- Unauthorized command ditolak

### BL-008 CLI Monitoring Command Set
Status: TODO
Priority: P1
Owner: Control Plane

Deliverables:
- `status`, `tail`, `inspect`, `pause/resume`, `stats --today`

Acceptance Criteria:
- CLI membaca status real service, bukan dummy output
- Exit code non-zero untuk command invalid

## P2 - Optimization

### BL-000 Rollout Gate (Sequence Enforcement)
Status: TODO
Priority: P2
Owner: Architecture/Policy

Deliverables:
- Checklist gate berurutan:
  1) deterministic baseline stable
  2) feature logging complete
  3) classifier/regime layer validated
  4) LLM context layer enabled

Acceptance Criteria:
- LLM context layer tidak boleh aktif sebelum gate 1-3 pass
- Setiap gate punya bukti test/metric

### BL-009 Adaptive Threshold Tuning
Status: TODO
Priority: P2
Owner: Learning Engine

Deliverables:
- Mekanisme update threshold berdasarkan outcome windows
- Snapshot versioning + rollback

Acceptance Criteria:
- Setiap update policy punya version + changelog
- Rollback ke versi sebelumnya < 1 menit

### BL-010 Regime-aware Risk Multiplier
Status: TODO
Priority: P2
Owner: Decision/Policy

Deliverables:
- Risk scaling berbasis volatility + news score

Acceptance Criteria:
- Risk multiplier selalu berada dalam cap mode policy
- Test untuk regime high/low volatility

## Sprint Suggestion

### Sprint 1 (P0)
- BL-001, BL-002, BL-003, BL-004, BL-004A

Definition of Done Sprint 1:
- Decision pipeline bisa jalan end-to-end walau AI gagal total
- Semua test P0 hijau

### Sprint 2 (P1)
- BL-005, BL-006, BL-007, BL-008

Definition of Done Sprint 2:
- Operator dapat monitor dan kontrol runtime via Telegram + CLI
- Outcome labeling dan tracing aktif untuk audit

### Sprint 3 (P2)
- BL-009, BL-010

Definition of Done Sprint 3:
- Adaptasi threshold terkendali dengan rollback aman
- Risk multiplier lebih adaptif terhadap regime market

## Risk Register Singkat

- R-001: AI timeout spike -> mitigasi: fallback deterministic + alert
- R-002: data drift fitur -> mitigasi: schema versioning + compatibility tests
- R-003: policy overfitting -> mitigasi: bounded updates + rollback snapshots
- R-004: command misuse -> mitigasi: auth + audit logging
