# BACKEND — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Backend & Crypto Lead, Team Savyasachi)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [ARCHITECTURE](ARCHITECTURE.md) · [DATA_MODEL](DATA_MODEL.md) · [API_SPEC](API_SPEC.md) · [INTEGRATIONS](INTEGRATIONS.md) · [SECURITY_ARCHITECTURE](../06-security-compliance/SECURITY_ARCHITECTURE.md)

---

## 1. Service Architecture & Directory Layout

RAHAT-SETU uses a **modular monolith** in Python `3.11+` (`3.12` recommended) with **FastAPI `0.168.x`**, Pydantic v2, and Uvicorn — easy for a 3-person team to run locally from one command (`Rule 03`) and cleanly splittable along module boundaries in `v1 (production)`.

```text
services/
├── api/
│   ├── pyproject.toml                # FastAPI, Pydantic v2, Uvicorn, SQLAlchemy 2, httpx, pytest
│   └── app/
│       ├── main.py                   # App factory, CORS, ProblemDetails handler, lifespan timers
│       ├── config.py                 # Pydantic Settings (reads .env; fails fast if K_srv missing in prod)
│       ├── db.py                     # SQLite 3.46+ (MVP WAL mode) / PostgreSQL 16-19 + PostGIS 3.7 (Prod)
│       ├── models.py                 # ORM tables E-01..E-10 matching DATA_MODEL.md
│       ├── schemas.py                # Pydantic v2 request/response DTOs aligned with api/openapi.yaml
│       ├── security.py               # RBAC/ABAC deps, JWT verify, GW mTLS header, DLT HMAC, rate limit
│       ├── audit.py                  # Hash-chained CERT-In 180d append-only logger (F-14)
│       ├── idempotency.py            # Idempotency-Key store (SQLite/PG MVP; Redis SET NX in Prod)
│       ├── logging_setup.py          # structlog JSON + automatic MSISDN/PIN/ABHA redaction processor
│       ├── routers/
│       │   ├── incidents.py          # API-01 commit, API-06 reveal, API-07 verify-dropoff
│       │   ├── sms.py                # API-02 inbound GSM-7 webhook, outbound SL/family SMS preview
│       │   ├── routing.py            # API-03 ETDC ranker, API-11 hospitals list
│       │   ├── hospitals.py          # API-04 PMAM ACK, API-05 4h TTL heartbeat
│       │   ├── edar.py               # API-08 Police SI auth, API-09 FHIR R4 / eDAR / TMS 2.0 bundle
│       │   └── ops.py                # API-10 audit chain verify, API-12 /v2/health
│       └── jobs/
│           ├── ack_cascade.py        # 90s web -> 180s SMS -> backup #2 hospital cascade (F-06)
│           ├── pulse_decay.py        # 4h TTL freshness decay + trust_score recalc (R-01)
│           └── sla_nudger.py         # 24h/48h eDAR countdown + T-6h SL SMS nudge (F-09)
├── codec/                            # Pure zero-I/O deterministic library (shared by API & tests)
│   ├── sms_codec.py                  # RS2 CR(80B)/2G-TXT(38B)/RV-SMS(32B)/AK(65B)/SL(62B) + GSM-7 check
│   ├── digipin_util.py               # Apache 2.0 DIGIPIN v1 encoder/decoder (4m×4m)
│   ├── commit_reveal.py              # Mode A (K_srv peppered) & Mode B SHA-256 + msisdn_hmac (5/yr cap)
│   ├── fhir_edar_export.py           # NRCeS FHIR R4 (4.0.1) + eDAR + TMS 2.0 JSON mapper
│   └── mist_normalizer.py            # M-03 deterministic non-diagnostic M/H/B/U rule extractor
├── routing/
│   ├── etdc_router.py                # M-01 deterministic ETDC scorer + Dec 2026 transfer-ban gate
│   ├── osrm_client.py                # OSRM 5.x HTTP client w/ cached matrix & Haversine fallback
│   └── freshness.py                  # 4h TTL decay multiplier curve (R-01)
└── sim/
    ├── sim_benchmark.py              # F-12 N=1,000 discrete-event Monte Carlo CLI + Rule 02 sweeps
    └── charts.py                     # Matplotlib PNG generator (saved to artifacts/sim/)
```

**Design Invariant:** `services/codec/` and `services/routing/etdc_router.py` perform **zero database or network I/O**. Every core safety invariant (byte lengths, `DIGIPIN`, `SHA-256` tamper rejection, transfer-ban skip logic) is unit-tested in `<2s` without spinning up FastAPI or a DB.

---

## 2. Database Abstraction (MVP vs Production)

| Concern | MVP (Hackathon) | v1 (90-Day Pilot / State Prod) |
|---|---|---|
| Engine | **SQLite `3.46+`** (`PRAGMA journal_mode=WAL; busy_timeout=5000;`) | **PostgreSQL `16–19.0` + PostGIS `3.7.0`** (AWS RDS PG `16–18` parity checked) |
| Geo Columns (`E-01`, `E-02`) | `lat REAL, lon REAL` + indexed bounding-box pre-filter | `GEOGRAPHY(POINT, 4326)` + `GIST` spatial index (`ST_DWithin` 500 m dedupe) |
| JSON Columns (`triage_flags`, `fhir_bundle_json`, `metrics_json`) | SQLite `TEXT` validated by Pydantic v2 | PostgreSQL `JSONB` with GIN index on `triage_flags` |
| Atomic Single-Use Reveal (`API-06`) | `BEGIN IMMEDIATE` transaction + conditional `UPDATE ... WHERE reveal_state='COMMITTED' AND reveal_tries < 5` | `SELECT ... FOR UPDATE` row lock + conditional `UPDATE` + `SERIALIZABLE` isolation guard |
| Migrations | Idempotent `scripts/init_db.py` executing DDL | **Alembic** forward-only versioned migrations (zero-downtime expand/contract) |

**Exact Atomic Reveal Transition (`API-06` — prevents race-condition double claims `R-04`):**
```python
# Pseudo-flow inside single DB transaction
row = tx.execute(
    text("""
        UPDATE incidents
        SET reveal_tries = reveal_tries + 1
        WHERE incident_id = :id AND reveal_state = 'COMMITTED' AND reveal_tries < 5
        RETURNING commit_hash, msisdn_hmac, geo_lat, geo_lon, committed_ts, reveal_tries
    """),
    {"id": incident_id},
).fetchone()
# If None -> 409 Conflict (already REVEALED or LOCKED)
# Constant-time verify hmac.compare_digest(computed_hash, row.commit_hash)
# On match -> SET reveal_state = 'REVEALED', insert rahveer_claims (check year_seq <= 5), append audit_event
# On mismatch and row.reveal_tries == 5 -> SET reveal_state = 'LOCKED', append audit_event
```
Notice why `reveal_tries` increments **before** digest comparison in the same atomic transaction: concurrent brute-force requests cannot bypass the `5`-attempt cap even under high parallelism.

---

## 3. Background Jobs & Queue Strategy

| Job | Trigger / Cadence | MVP Implementation | v1 (Production) Implementation | Failure Behaviour |
|---|---|---|---|---|
| **ACK Cascade (`F-06`)** | `90s` web offer timeout → emit `AK` SMS prompt (`180s` wait) → `EXPIRED` → offer backup #2 | `asyncio.create_task` persisted via `dispatch_offers.offered_at` scan every `5s` | **AWS SQS Delayed Queues** (or Redis Streams + Celery/Arq worker) | Restart-safe: startup reconciles all `OFFERED` rows past deadline |
| **Pulse Freshness Decay (`R-01`)** | Every `60s` scan `hospitals.last_pulse_at` | In-process FastAPI lifespan loop | Scheduled ECS/Cron task writing decay state | Never drops a hospital to `null`; adds unverified penalty + 10s voice-confirm flag |
| **`eDAR` SLA Nudger (`F-09`)** | Every `60s` check `sla_due_at - now <= 6h` (`T-6h` window) | In-process loop writes `sms_deliveries` (`SL` `62 B` simulated preview) | Worker calls Exotel/DLT SMS API with `Idempotency-Key` | At-least-once check guarded by unique `(incident_id, frame_type='SL', nudge_stage='T-6H')` |
| **Audit Chain Verifier (`F-14`)** | On-demand via `API-10` + nightly cron | Synchronous replay inside `GET /v2/audit/{id}/timeline` | Nightly AWS Lambda + S3 Object Lock (`WORM`) digest anchor in `ap-south-1` | Alerts on-call (Sev-1) if any `prev_hash` link breaks |

**MVP Restart Safety:** Even though MVP uses in-process `asyncio` loops inside Uvicorn lifespan (`--workers 1` for SQLite), **all timers read durable DB timestamps** (`offered_at`, `last_pulse_at`, `sla_due_at`). Killing and restarting the server loses zero SLA clocks.

---

## 4. Caching Strategy

| Data | Layer | TTL | Invalidation |
|---|---|---|---|
| Hospital roster (`E-02`, ~15–25 seed / ~789 state GJAY) | In-memory dict (MVP) / Redis `7.x` (Prod) | `30s` | Immediate bust on `API-04` ACK or `API-05` pulse |
| OSRM corridor matrix (district centroids → hospitals) | Local JSON cache (`data/seed/`) | Static / `24h` refresh | Rebuilt via script when hospital roster changes |
| Idempotency response cache | SQLite/PG table (MVP) / Redis (Prod) | `24h` | TTL expiry |
| SMS gateway rate-limit token bucket (`R-08`) | In-memory (MVP) / Redis Lua atomic script (Prod) | Sliding `60s` + `24h` per `msisdn_hmac` | Auto-decay (e.g., max `5 SMS / 10 min`, `20 / 24h` per hashed MSISDN) |

---

## 5. Authentication & Authorisation Model (RBAC + ABAC)

| Role / Caller | Auth Mechanism (MVP) | Auth Mechanism (v1 Prod) | Allowed Endpoints (`API-xx`) | ABAC Scope Rule |
|---|---|---|---|---|
| **SMS/IVR Gateway** (`P-01` ingress) | Static dev bearer + HMAC header (`X-RS2-Sig`) | **mTLS client cert** + DLT webhook **HMAC-SHA256** + timestamp skew `<300s` | `API-01`, `API-02` | Gateway-only; raw PIN stripped in-memory before persist (`R-11`) |
| **`Rakshak` PWA** (`F-03`) | Dev JWT (`role=RAKSHAK`) | OTP-bound short-lived JWT (`15m`) | `API-01` (`Mode B`), `API-12` | Cannot query hospital internals or other helpers' incidents |
| **`108` CAD / Dispatcher** (`P-03`) | Dev JWT (`role=CAD_108`) | OIDC SSO / mTLS service token | `API-03`, `API-06`, `API-07`, `API-11` | District-scoped (`district_code`) |
| **`Arogya Mitra` PMAM** (`P-04`) | Dev JWT (`role=PMAM`, `org_id=JPRKL01`) | State OIDC SSO + MFA | `API-04`, `API-05`, `API-06`, `API-09`, `API-11` | **`org_id == path.hospital_id`** (cannot ACK for another hospital!) |
| **ER Physician** (`P-05`) | Dev JWT (`role=ER_MD`) | HPR/OIDC SSO | `API-09` (read), `API-11` | Assigned `hospital_id` only; zero helper PII exposed |
| **Police SI (`eDAR`)** (`P-06`) | Dev JWT (`role=POLICE_SI`) | Police PS OIDC SSO + MFA | `API-08`, `API-09` (read), `API-10` | Assigned police-station jurisdiction / `district_code` |
| **NHM / SHAS Auditor** | Dev JWT (`role=AUDITOR`) | Gov SSO read-only | `API-10`, `API-11`, `API-12` | Read-only; no PII reveal access |

> **Zero Secret Fallback in Prod:** `config.py` asserts `ENV != "production"` if `K_SRV`, `K_VEL`, or `JWT_SECRET` are unset or match placeholder strings.

---

## 6. Validation, Error Handling & GSM-7 Hygiene

1. **Strict Pydantic v2 DTOs:** `model_config = ConfigDict(extra="forbid")` rejects unknown JSON fields (blocks mass-assignment attacks).
2. **Coordinate & Frame Bounds:** `lat ∈ [6.0, 38.0]`, `lon ∈ [68.0, 98.0]` (India bounding box; strict corridor check in pilot); GSM-7 ASCII regex `^[\x20-\x7E]+$` plus **exact GSM-7 septet counter** (remembering `|` costs **2 septets** due to `0x1B 0x40` escape; hard cap `<= 160` septets).
3. **RFC 9457 Problem Details** for all errors — never leaking stack traces, SQL, or `commit_hash` preimages:
   ```json
   {
     "type": "https://rahat-setu.in/errors/reveal-locked",
     "title": "Reveal Locked",
     "status": 423,
     "detail": "Maximum 5 reveal attempts exceeded; escalated to manual DEC verification.",
     "instance": "/v2/incidents/OD-SNG-26-08841/reveal",
     "trace_id": "req_01J..."
   }
   ```
4. **Standard HTTP Status Codes:** `200`/`201` success · `400` malformed SMS/DIGIPIN · `401`/`403` auth/ABAC violation · `404` unknown incident/hospital · `409` duplicate `commit_hash`, duplicate `(±500m, ±15m)` crash, or already-`REVEALED` · `422` Pydantic schema fail · `423` `reveal_state == 'LOCKED'` · `429` SMS token-bucket hit · `503` DB unreachable.
5. **PIN Scrubbing Middleware (`R-11`):** `sms.py` parses `2G-TXT` (`38 B`) / `RV-SMS` (`32 B`) from raw request body, computes peppered `SHA-256` in a local variable, zeroes/drops the reference before calling `audit.py` or `structlog`. Raw request bodies for `/v2/sms/inbound` and `/v2/incidents/*/reveal` are **excluded** from access logs, reverse-proxy logs, and Sentry/OTel spans.
6. **Health Endpoint (`API-12`):** `GET /v2/health` returns:
   ```json
   {
     "status": "ok",
     "db": "sqlite_wal",
     "version": "2.1.0-mvp",
     "mdsw_boundary": "logistics_only",
     "data_mode": "SIMULATED_SEED_MIXED",
     "bhashini_enabled": false
   }
   ```

---

## 7. Idempotency & Deduplication

- **Request-level:** `Idempotency-Key` header cached `(key, caller_id, route) → (status_code, response_json)` for 24h. Replaying a request with a *different* payload hash under the same key returns `422 Conflict`.
- **Domain-level (`R-04`):**
  - `UNIQUE(commit_hash)` prevents duplicate `Rah-Veer` commitments.
  - Spatial-temporal dedupe flags secondary submissions within `(±500 m Haversine, ±15 min)` as linked duplicate reports of the same `incident_id` rather than opening competing payouts.
  - `rahveer_claims` enforces `year_seq <= 5` per `msisdn_hmac` per calendar year (mirrors `Rah-Veer` scheme cap).
