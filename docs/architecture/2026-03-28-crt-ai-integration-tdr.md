# Technical Decision Record: Integrasi AI untuk CRT EA

Date: 2026-03-28
Status: Accepted
Scope: CRT semi-auto stack (MT5 EA + VPS decision hub)

## Context
Kita butuh integrasi AI untuk strategi CRT tanpa merusak reliability eksekusi trading.
Target sistem saat ini:
- MT5 EA untuk deteksi/event sinyal
- Service backend (gateway, decision, learning, control)
- Operasional 24/7 (systemd)
- Kontrol via Telegram dan CLI

Masalah utama:
- Menentukan peran AI yang meningkatkan quality sinyal
- Menjaga risk engine tetap deterministic dan auditable
- Menghindari mode "AI eksekusi penuh" yang sulit dikendalikan

## Decision
AI diintegrasikan sebagai **decision-support layer**, bukan eksekutor order utama.

Model operasional yang dipilih:
1. Execution tetap deterministic di layer MT5/EA + risk rules.
2. AI dipakai untuk:
   - signal quality filter
   - regime/context scoring
   - risk multiplier suggestion
   - explanation/reason codes
3. Final keputusan risk tetap ditentukan policy engine berbasis aturan.

Mode adopsi untuk MVP:
- Mode utama: **AI sebagai filter** (ALLOW/BLOCK/REDUCE_SIZE/EXIT_EARLY).
- Mode lanjutan: AI sebagai sizing engine setelah metrik stabil.
- Mode autonomous penuh: **ditolak** untuk scope saat ini.

## Rationale
Alasan memilih decision-support:
- Lebih aman untuk live trading dibanding autonomous execution.
- Lebih mudah diaudit: setiap keputusan AI dapat dicatat sebagai score + reason.
- Failure mode lebih terkontrol: saat AI degrade, sistem tetap bisa jalan mode baseline.
- Selaras dengan arsitektur repo saat ini (gateway -> decision -> learning -> control).

## Chosen Architecture Pattern
Pipeline yang dipakai:
1. Rule Engine (CRT setup detection & hard filters)
2. Feature Builder (snapshot market state terstruktur)
3. AI Scorer (output terstruktur)
4. Risk/Policy Engine (final action)
5. Learning Loop (label outcome, update policy)

### Standard AI Output Contract
AI wajib mengembalikan JSON terstruktur:
- `score_entry` (0-100)
- `score_regime` (0-100)
- `risk_multiplier` (0.0-1.0+ dibatasi policy)
- `action_hint` (`ALLOW|BLOCK|REDUCE_SIZE|EXIT_EARLY`)
- `reason_codes` (array string)

## Data Interface Principles
- Jangan kirim chart mentah ke LLM untuk keputusan utama.
- Kirim fitur numerik/boolean yang bisa dibacktest dan diaudit.
- Semua output AI divalidasi schema sebelum dipakai.

Contoh fitur minimum:
- symbol, timeframe, session
- spread, volatility proxy (ATR ratio)
- range candle stats, wick/body ratio
- liquidity sweep flag
- FVG distance/confluence flags
- HTF bias marker
- current DD/exposure state

## Alternatives Considered
1. AI autonomous execution penuh
- Rejected: risk operasional tinggi, auditability rendah, failure mode kompleks.

2. No AI (pure deterministic)
- Rejected: kehilangan adaptasi konteks/regime dan kualitas filtering.

3. AI hanya untuk narasi tanpa scoring
- Rejected: nilai trading langsung terlalu kecil.

## Consequences
### Positive
- Kualitas sinyal meningkat tanpa melepas kontrol risk.
- Sistem tetap robust saat AI timeout/degrade.
- Mudah dievaluasi dengan ablation test (AI vs baseline).

### Negative
- Kompleksitas backend bertambah (schema validation, fallback, observability).
- Perlu disiplin data logging untuk learning loop.

## Guardrails
- Hard filters berjalan sebelum AI.
- Jika AI gagal: fallback ke baseline deterministic policy.
- AI tidak boleh bypass max risk, spread gate, atau session gate.
- Semua keputusan terekam dengan model trace + reason code.

## Implementation Notes (for this repo)
- Decision engine sudah ada (`services/decision/*`) dan menjadi titik integrasi AI utama.
- OpenRouter routing client sudah tersedia dan dipakai untuk model fallback.
- Layer berikutnya yang diprioritaskan:
  1. signal-to-feature builder
  2. strict decision schema validator
  3. policy gate dengan mode safe/normal/aggressive
  4. outcome labeling ke learning updater

## Success Criteria
- AI integration tidak menurunkan stabilitas pipeline 24/7.
- Decision packet tetap valid walau AI timeout/fallback.
- Forward test menunjukkan peningkatan quality metric vs baseline deterministic.

## Out of Scope
- Jaminan profit.
- Fully autonomous order execution oleh LLM.
- Tick-level HFT style AI control.

## Rollout Sequence (Wajib)
Implementasi dilakukan berurutan:
1. Baseline deterministic CRT (tanpa AI sebagai penentu arah utama)
2. Feature logging terstruktur
3. Regime/classifier scoring (non-LLM jika cocok)
4. LLM untuk context reasoning, explanation, dan policy suggestion

Urutan ini dipilih untuk menjaga auditability, latency, dan safety saat live.
