# DATA_MODEL — RAHAT-SETU v2.1
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah & Suraj Saggam** · Status: **Baseline v1.0** · Last updated: **2026-12-23**
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [ARCHITECTURE](ARCHITECTURE.md) · [API_SPEC](API_SPEC.md) · [ADR-0002](adr/ADR-0002-hash-commit-reveal-rahveer.md) · [ADR-0004](adr/ADR-0004-sqlite-mvp-postgres-postgis-prod.md)

---

## 1. Entity-Relationship Diagram (`E-01` – `E-10`)

```mermaid
erDiagram
    INCIDENTS ||--o{ DISPATCH_OFFERS : "receives"
    HOSPITALS ||--o{ DISPATCH_OFFERS : "ranked_for"
    INCIDENTS ||--o{ AUDIT_EVENTS : "logs_chain"
    INCIDENTS ||--o| RAHVEER_CLAIMS : "commit_claim"
    INCIDENTS ||--o{ PARAMEDIC_VERIFICATIONS : "dropoff_check"
    HOSPITALS ||--o{ PARAMEDIC_VERIFICATIONS : "verified_at"
    INCIDENTS ||--o| EDAR_PACKETS : "generates"
    INCIDENTS ||--o{ SMS_DELIVERIES : "dispatches"
    USERS_ROLES ||--o{ EDAR_PACKETS : "authenticates"
    USERS_ROLES ||--o{ AUDIT_EVENTS : "acts_in"
    SIM_RUNS

    INCIDENTS {
        varchar incident_id PK "OD-SNG-26-08841"
        char commit_hash UK "SHA-256 hex (64)"
        char msisdn_hmac "HMAC-SHA256(K_vel, MSISDN)"
        varchar ingress_mode "IVR_2G|SMS_2G|RAKSHAK_APP|CAD_108"
        geography geo_point "POINT(4326)"
        char digipin "10 chars unhyphenated"
        jsonb triage_flags "M/H/B/U non-diagnostic"
        varchar severity_tier "RED|AMBER"
        varchar reveal_state "COMMITTED|REVEALED|LOCKED"
        smallint reveal_tries "0..5"
        timestamptz sla_due_at "+48h RED / +24h AMBER"
        varchar edar_status "PENDING|AUTHENTICATED|LAPSED|EXEMPT"
    }
    HOSPITALS {
        varchar hospital_id PK "JPRKL01"
        char district_code "SNG|KHD"
        varchar ownership "GOVT|GJAY_PVT|TRUST"
        geography geo_point "POINT(4326)"
        boolean has_ct_24x7
        boolean has_icu
        boolean has_blood_bank
        boolean trauma_team
        smallint icu_free
        smallint ct_queue_min
        boolean gjay_empanelled
        boolean pmrahat_active
        timestamptz last_pulse_at "4h TTL decay"
        numeric trust_score "0.00..1.00"
    }
    DISPATCH_OFFERS {
        uuid offer_id PK
        varchar incident_id FK
        varchar hospital_id FK
        numeric etdc_min
        varchar skip_reason
        varchar channel "WEB|SMS|IVR"
        varchar status "OFFERED|ACCEPTED|DECLINED|EXPIRED"
        timestamptz offered_at
        timestamptz acked_at
    }
    AUDIT_EVENTS {
        bigserial seq_id PK
        varchar incident_id FK
        varchar actor_role
        varchar event_type
        char payload_hash "SHA-256"
        char prev_hash "SHA-256 chain link"
        timestamptz recorded_at
    }
    RAHVEER_CLAIMS {
        uuid claim_id PK
        varchar incident_id FK
        char commit_hash UK
        char msisdn_hmac "5/yr cap index"
        varchar dec_status "PENDING_DEC|APPROVED|REJECTED|LOCKED"
        smallint year_seq "1..5"
        timestamptz verified_at
    }
    PARAMEDIC_VERIFICATIONS {
        uuid verif_id PK
        varchar incident_id FK
        varchar hospital_id FK
        boolean ct_worked
        boolean turned_away
        varchar notes_code
        timestamptz submitted_at
    }
    EDAR_PACKETS {
        uuid packet_id PK
        varchar incident_id FK
        varchar tms_treatment_id
        jsonb fhir_bundle_json "Minimized R4"
        smallint auth_window_hr "24 or 48"
        uuid authenticated_by FK
        timestamptz authenticated_at
    }
    SMS_DELIVERIES {
        uuid msg_id PK
        varchar incident_id FK
        varchar frame_type "CR|2G_TXT|RV_SMS|AK|SL|CARE_CARD"
        varchar direction "IN|OUT"
        smallint ascii_bytes "<=160"
        varchar status "QUEUED|SENT|DELIVERED|FAILED"
        timestamptz created_at
    }
    USERS_ROLES {
        uuid user_id PK
        varchar role "ADMIN|CAD_108|PMAM|ER_VIEW|POLICE_SI|NHM_AUDIT"
        varchar org_id
        char district_code
        varchar auth_subject UK
        boolean active
    }
    SIM_RUNS {
        uuid run_id PK
        integer seed
        integer n_crashes
        numeric stale_rate
        numeric speed_mult
        numeric median_saved_min
        numeric trap_rate_pct
        jsonb metrics_json
    }
```

---

## 2. PII Classification Legend (`DPDP Act 2023` / `CERT-In 2022`)

| Class | Meaning | Storage Rule |
|---|---|---|
| **PII-NONE** | Operational/facility/aggregate data; no identifiable person | Standard DB storage |
| **PII-PSEUDO** | Pseudonymous identifier (`msisdn_hmac`, `temp_uuid`, `commit_hash`) — cannot be reversed without server secret or external registry | Excluded from `FHIR R4` clinical exports (`commit_hash`/`msisdn_hmac`); access logged |
| **PII-SENSITIVE** | Direct personal/health link (`ABHA`, raw phone, raw PIN) | **Raw PIN & raw bystander MSISDN are NEVER persisted in core tables.** Masked/optional `victim_abha_ref` stays only in v1 vault post-stabilisation. |

---

## 3. Entity Specifications (`E-01` – `E-10`)

### `E-01` — `incidents`
Purpose: Core emergency logistics record (one row per crash after `(±500m, ±15min)` dedupe).  
Retention: **7 years** (aligned with MoRTH `eDAR` / MV Act evidentiary retention); `msisdn_hmac` key rotation annually after `Rah-Veer` `5/yr` cap audit window (18 months).

| Field | PG Type | Constraints / Default | Index | PII Class | Notes |
|---|---|---|---|---|---|
| `incident_id` | `VARCHAR(20)` | `PRIMARY KEY` | PK | PII-NONE | Format `OD-{DIST}-{YY}-{SEQ}` e.g. `OD-SNG-26-08841` |
| `commit_hash` | `CHAR(64)` | `NOT NULL UNIQUE` | UK | PII-PSEUDO | Full lowercase hex `SHA-256`; only prefix `H[0:24]` crosses wire |
| `msisdn_hmac` | `CHAR(64)` | `NOT NULL` | B-tree (`msisdn_hmac`, `created_at`) | PII-PSEUDO | `HMAC-SHA256(K_vel, E164_MSISDN)` for `5/yr` cap |
| `ingress_mode` | `VARCHAR(12)` | `NOT NULL CHECK IN (...)` | — | PII-NONE | `IVR_2G`, `SMS_2G`, `RAKSHAK_APP`, `CAD_108` |
| `geo_point` | `GEOGRAPHY(POINT,4326)` | `NOT NULL` | GiST | PII-NONE | Crash coordinates (public road corridor) |
| `digipin` | `CHAR(10)` | `NULL` | B-tree | PII-NONE | Unhyphenated 10-char `DIGIPIN` (`2M2KC6K2TM`); formatted `2M2-KC6-K2TM` in API/UI |
| `triage_flags` | `JSONB` | `NOT NULL` | — | PII-NONE | Non-diagnostic logistics keys `{"M":"M2","H":"H0","B":"B1","U":"U1"}` |
| `severity_tier` | `VARCHAR(6)` | `NOT NULL CHECK IN ('RED','AMBER')` | B-tree | PII-NONE | `RED` (`48h` eDAR) vs `AMBER` (`24h` eDAR) |
| `reveal_state` | `VARCHAR(10)` | `DEFAULT 'COMMITTED' CHECK (...)` | B-tree | PII-NONE | `COMMITTED` → `REVEALED` or `LOCKED` (atomic!) |
| `reveal_tries` | `SMALLINT` | `DEFAULT 0 CHECK (0..5)` | — | PII-NONE | Locks at `5` failed PIN attempts |
| `sla_due_at` | `TIMESTAMPTZ` | `NULL` | Partial (`edar_status='PENDING'`) | PII-NONE | Set on reveal/intake (`+48h` RED / `+24h` AMBER) |
| `edar_status` | `VARCHAR(12)` | `DEFAULT 'PENDING' CHECK (...)` | B-tree | PII-NONE | `PENDING`, `AUTHENTICATED`, `LAPSED`, `EXEMPT` |
| `temp_victim_uuid` | `UUID` | `NOT NULL` | UK | PII-PSEUDO | Zero-biometric admission ID (`ADR-0006`); links to ABHA later |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT NOW()` | B-tree | PII-NONE | UTC ISO-8601 |

### `E-02` — `hospitals`
Purpose: Trauma-capability registry (public + GJAY-empanelled private facilities per Odisha 10 Dec 2026 SOP).  
Retention: Active while operational; soft-delete (`active=false`) retained 5 years for NHM audits.

| Field | PG Type | Constraints / Default | Index | PII Class | Notes |
|---|---|---|---|---|---|
| `hospital_id` | `VARCHAR(16)` | `PRIMARY KEY` | PK | PII-NONE | e.g. `JPRKL01`, `RGHRKL1`, `CHCLAHN` |
| `district_code` | `CHAR(3)` | `NOT NULL` | B-tree | PII-NONE | `SNG` (Sundargarh), `KHD` (Khordha) |
| `ownership` | `VARCHAR(8)` | `CHECK IN ('GOVT','GJAY_PVT','TRUST')` | B-tree | PII-NONE | Tracks Dec 2026 GJAY RTA cohort |
| `geo_point` | `GEOGRAPHY(POINT,4326)` | `NOT NULL` | GiST | PII-NONE | Facility entrance pin |
| `has_ct_24x7` | `BOOLEAN` | `NOT NULL` | Composite | PII-NONE | Hard gate for `(U1\|B1\|M2+H0)` |
| `has_icu` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | — | PII-NONE | Capability flag |
| `has_blood_bank` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | — | PII-NONE | Capability flag |
| `trauma_team` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | Composite | PII-NONE | Hard gate paired with `has_ct_24x7` |
| `icu_free` | `SMALLINT` | `DEFAULT 0 CHECK (>=0)` | — | PII-NONE | Updated via 1-tap `pulse` (`API-05`) |
| `ct_queue_min` | `SMALLINT` | `DEFAULT 15 CHECK (>=0)` | — | PII-NONE | Estimated CT wait time (`T_queue`) |
| `gjay_empanelled` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | — | PII-NONE | ~789 Odisha GJAY private hospitals |
| `pmrahat_active` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | — | PII-NONE | Cashless `₹1.5L/7d` desk ready |
| `last_pulse_at` | `TIMESTAMPTZ` | `NULL` | B-tree | PII-NONE | `>4h` age decays freshness factor |
| `trust_score` | `NUMERIC(3,2)` | `DEFAULT 0.85 CHECK (0..1)` | — | PII-NONE | Penalized by `CT:DOWN` / turn-aways (`R-03`) |

*(MVP seed columns `name`, `is_simulated_seed BOOLEAN DEFAULT TRUE`, and `hfr_id` are included in the DDL below so UI clearly labels live bed/CT status as `SIMULATED_SEED` per `R-09`.)*

### `E-03` — `dispatch_offers`
Purpose: Records every hospital candidate offer, `ETDC` score, skip reason, ACK channel, and SLA outcome.  
Retention: **7 years** (NHM audit & `CT:DOWN` dispute evidence). All fields **PII-NONE**.

### `E-04` — `audit_events`
Purpose: Append-only, tamper-evident hash-chained trail (`prev_hash` → `payload_hash`) for `CERT-In` 180-day compliance (`F-14`).  
Retention: **180 days hot** (DB / CloudWatch) + **7 years cold WORM** (`S3 Object Lock`, v1). All fields **PII-NONE** (`payload_hash` commits canonical redacted JSON, never raw PII).

### `E-05` — `rahveer_claims`
Purpose: Tracks `₹25,000 Rah-Veer` reward eligibility post-reveal, enforcing `5/yr` per `msisdn_hmac` cap & 3-party quorum before DEC review (`R-04`).  
Retention: **7 years** (PFMS financial audit). `msisdn_hmac` is **PII-PSEUDO**; all others **PII-NONE**.

### `E-06` — `paramedic_verifications`
Purpose: 2-second drop-off audit from `108` EMRI paramedic (`ct_worked`, `turned_away`, `notes_code`) triggering SHAS/CGRMS `14555` escalation (`F-10`).  
Retention: **7 years**. All fields **PII-NONE**.

### `E-07` — `edar_packets`
Purpose: Stores pre-filled `TMS 2.0` reference + minimized NRCeS `FHIR R4` bundle + police SI authentication record (`F-08`, `F-09`).  
Retention: **7 years** (MV Act / `eDAR` alignment). `fhir_bundle_json` excludes helper `commit_hash` & `msisdn_hmac` (**PII-PSEUDO** for `temp_victim_uuid` only; no plaintext patient name/Aadhaar in MVP).

### `E-08` — `sms_deliveries`
Purpose: Audits every GSM-7 frame (`CR`, `2G_TXT`, `RV_SMS`, `AK`, `SL`, `CARE_CARD`) byte count & delivery state without storing raw PIN or SMS body (`R-11`).  
Retention: **180 days** (`CERT-In` + DLT billing reconciliation). All fields **PII-NONE**.

### `E-09` — `users_roles`
Purpose: RBAC subjects for `ADMIN`, `CAD_108`, `PMAM`, `ER_VIEW`, `POLICE_SI`, `NHM_AUDIT`.  
Retention: Active + **1 year** post-deactivation (access audit). `auth_subject` is **PII-PSEUDO** (OIDC/SSO subject UUID, not raw email/Aadhaar).

### `E-10` — `sim_runs`
Purpose: Reproducible metadata & output metrics for `N=1,000` Monte Carlo and Rule 02 failure sweeps (`F-12`).  
Retention: Indefinite (non-personal benchmark history). All fields **PII-NONE**.

---

## 4. Production DDL — PostgreSQL `16–19.0` + PostGIS `3.7.0`

> Uses portable PG `16–19.0` SQL (compatible with AWS RDS PostgreSQL `16–18` as well as self-hosted PG `19.0` + PostGIS `3.7.0`).

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- E-09: Users & Roles (RBAC)
CREATE TABLE users_roles (
  user_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  role          VARCHAR(16) NOT NULL
                CHECK (role IN ('ADMIN','CAD_108','PMAM','ER_VIEW','POLICE_SI','NHM_AUDIT')),
  org_id        VARCHAR(32) NOT NULL,
  district_code CHAR(3)     NOT NULL,
  auth_subject  VARCHAR(128) NOT NULL UNIQUE,
  active        BOOLEAN     NOT NULL DEFAULT TRUE,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- E-01: Incidents
CREATE TABLE incidents (
  incident_id      VARCHAR(20) PRIMARY KEY,
  commit_hash      CHAR(64)    NOT NULL UNIQUE,
  msisdn_hmac      CHAR(64)    NOT NULL,
  ingress_mode     VARCHAR(12) NOT NULL
                   CHECK (ingress_mode IN ('IVR_2G','SMS_2G','RAKSHAK_APP','CAD_108')),
  geo_point        GEOGRAPHY(POINT,4326) NOT NULL,
  digipin          CHAR(10),                          -- unhyphenated: 2M2KC6K2TM
  triage_flags     JSONB       NOT NULL,              -- {"M":"M2","H":"H0","B":"B1","U":"U1"}
  severity_tier    VARCHAR(6)  NOT NULL CHECK (severity_tier IN ('RED','AMBER')),
  reveal_state     VARCHAR(10) NOT NULL DEFAULT 'COMMITTED'
                   CHECK (reveal_state IN ('COMMITTED','REVEALED','LOCKED')),
  reveal_tries     SMALLINT    NOT NULL DEFAULT 0 CHECK (reveal_tries BETWEEN 0 AND 5),
  temp_victim_uuid UUID        NOT NULL UNIQUE DEFAULT gen_random_uuid(),
  sla_due_at       TIMESTAMPTZ,
  edar_status      VARCHAR(12) NOT NULL DEFAULT 'PENDING'
                   CHECK (edar_status IN ('PENDING','AUTHENTICATED','LAPSED','EXEMPT')),
  created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_incidents_geo       ON incidents USING GIST (geo_point);
CREATE INDEX idx_incidents_hmac_time ON incidents (msisdn_hmac, created_at DESC);
CREATE INDEX idx_incidents_sla_pend  ON incidents (sla_due_at) WHERE edar_status = 'PENDING';

-- E-02: Hospitals
CREATE TABLE hospitals (
  hospital_id     VARCHAR(16) PRIMARY KEY,
  name            VARCHAR(120) NOT NULL,
  hfr_id          VARCHAR(32),
  district_code   CHAR(3)     NOT NULL,
  ownership       VARCHAR(8)  NOT NULL CHECK (ownership IN ('GOVT','GJAY_PVT','TRUST')),
  geo_point       GEOGRAPHY(POINT,4326) NOT NULL,
  has_ct_24x7     BOOLEAN     NOT NULL,
  has_icu         BOOLEAN     NOT NULL DEFAULT FALSE,
  has_blood_bank  BOOLEAN     NOT NULL DEFAULT FALSE,
  trauma_team     BOOLEAN     NOT NULL DEFAULT FALSE,
  icu_free        SMALLINT    NOT NULL DEFAULT 0 CHECK (icu_free >= 0),
  ct_queue_min    SMALLINT    NOT NULL DEFAULT 15 CHECK (ct_queue_min >= 0),
  gjay_empanelled BOOLEAN     NOT NULL DEFAULT FALSE,
  pmrahat_active  BOOLEAN     NOT NULL DEFAULT FALSE,
  last_pulse_at   TIMESTAMPTZ,
  trust_score     NUMERIC(3,2) NOT NULL DEFAULT 0.85 CHECK (trust_score BETWEEN 0 AND 1),
  is_simulated_seed BOOLEAN   NOT NULL DEFAULT FALSE
);
CREATE INDEX idx_hospitals_geo  ON hospitals USING GIST (geo_point);
CREATE INDEX idx_hospitals_dist ON hospitals (district_code, has_ct_24x7, trauma_team);

-- E-03: Dispatch Offers
CREATE TABLE dispatch_offers (
  offer_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id  VARCHAR(20) NOT NULL REFERENCES incidents(incident_id),
  hospital_id  VARCHAR(16) NOT NULL REFERENCES hospitals(hospital_id),
  etdc_min     NUMERIC(5,1) NOT NULL,
  skip_reason  VARCHAR(64),
  channel      VARCHAR(8)  NOT NULL DEFAULT 'WEB' CHECK (channel IN ('WEB','SMS','IVR')),
  status       VARCHAR(10) NOT NULL CHECK (status IN ('OFFERED','ACCEPTED','DECLINED','EXPIRED')),
  offered_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  acked_at     TIMESTAMPTZ
);
CREATE INDEX idx_offers_incident ON dispatch_offers (incident_id, offered_at DESC);

-- E-04: Append-Only Hash-Chained Audit Log (CERT-In 180d hot + 7y WORM)
CREATE TABLE audit_events (
  seq_id       BIGSERIAL PRIMARY KEY,
  incident_id  VARCHAR(20) NOT NULL REFERENCES incidents(incident_id),
  actor_role   VARCHAR(20) NOT NULL,
  event_type   VARCHAR(32) NOT NULL,
  payload_hash CHAR(64)    NOT NULL,
  prev_hash    CHAR(64)    NOT NULL,
  recorded_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_audit_incident ON audit_events (incident_id, seq_id ASC);

-- E-05: Rah-Veer Claims (5/yr cap per msisdn_hmac)
CREATE TABLE rahveer_claims (
  claim_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id  VARCHAR(20) NOT NULL UNIQUE REFERENCES incidents(incident_id),
  commit_hash  CHAR(64)    NOT NULL UNIQUE,
  msisdn_hmac  CHAR(64)    NOT NULL,
  dec_status   VARCHAR(16) NOT NULL DEFAULT 'PENDING_REVEAL'
               CHECK (dec_status IN ('PENDING_REVEAL','PENDING_DEC','APPROVED','REJECTED','LOCKED','CAP_EXCEEDED')),
  year_seq     SMALLINT    CHECK (year_seq BETWEEN 1 AND 5),
  verified_at  TIMESTAMPTZ,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_claims_hmac_yr ON rahveer_claims (msisdn_hmac, created_at DESC);

-- E-06: Paramedic 2s Drop-Off Verifications
CREATE TABLE paramedic_verifications (
  verif_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id  VARCHAR(20) NOT NULL REFERENCES incidents(incident_id),
  hospital_id  VARCHAR(16) NOT NULL REFERENCES hospitals(hospital_id),
  ct_worked    BOOLEAN     NOT NULL,
  turned_away  BOOLEAN     NOT NULL DEFAULT FALSE,
  notes_code   VARCHAR(24),                           -- e.g. CT_DOWN, NO_BED, GATE_REFUSED
  submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_verif_hosp ON paramedic_verifications (hospital_id, submitted_at DESC);

-- E-07: eDAR + TMS 2.0 + Minimized FHIR R4 Packets
CREATE TABLE edar_packets (
  packet_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id      VARCHAR(20) NOT NULL UNIQUE REFERENCES incidents(incident_id),
  tms_treatment_id VARCHAR(32),
  fhir_bundle_json JSONB       NOT NULL,
  auth_window_hr   SMALLINT    NOT NULL CHECK (auth_window_hr IN (24, 48)),
  authenticated_by UUID        REFERENCES users_roles(user_id),
  authenticated_at TIMESTAMPTZ,
  updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- E-08: GSM-7 SMS Delivery Log (no PIN / no raw MSISDN body!)
CREATE TABLE sms_deliveries (
  msg_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  incident_id  VARCHAR(20) REFERENCES incidents(incident_id),
  frame_type   VARCHAR(12) NOT NULL
               CHECK (frame_type IN ('CR','2G_TXT','RV_SMS','AK','SL','CARE_CARD')),
  direction    VARCHAR(3)  NOT NULL CHECK (direction IN ('IN','OUT')),
  ascii_bytes  SMALLINT    NOT NULL CHECK (ascii_bytes <= 160),
  gsm7_septets SMALLINT    NOT NULL CHECK (gsm7_septets <= 160),
  status       VARCHAR(10) NOT NULL CHECK (status IN ('QUEUED','SENT','DELIVERED','FAILED')),
  created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_sms_incident ON sms_deliveries (incident_id, created_at DESC);

-- E-10: Monte Carlo Simulation Runs (F-12)
CREATE TABLE sim_runs (
  run_id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  seed             INTEGER      NOT NULL,
  n_crashes        INTEGER      NOT NULL CHECK (n_crashes > 0),
  stale_rate       NUMERIC(4,3) NOT NULL CHECK (stale_rate BETWEEN 0 AND 1),
  speed_mult       NUMERIC(4,3) NOT NULL CHECK (speed_mult > 0),
  median_saved_min NUMERIC(5,2) NOT NULL,
  trap_rate_pct    NUMERIC(5,2) NOT NULL,
  metrics_json     JSONB        NOT NULL,
  created_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Operational Helper: Idempotency Keys (supports Idempotency-Key header, 24h TTL)
CREATE TABLE idempotency_keys (
  idem_key      VARCHAR(64) PRIMARY KEY,
  endpoint      VARCHAR(64) NOT NULL,
  response_code SMALLINT    NOT NULL,
  response_body JSONB       NOT NULL,
  expires_at    TIMESTAMPTZ NOT NULL
);
```

---

## 5. SQLite `3.46+` MVP Parity Notes

To guarantee zero-config offline demos (`ADR-0004`), the SQLAlchemy `2.x` repository maps types transparently when `DATABASE_URL=sqlite:///./data/rahat_setu.db`:

| PG / PostGIS Feature | SQLite `3.46+` MVP Equivalent |
|---|---|
| `GEOGRAPHY(POINT,4326)` + GiST | Separate `lat REAL NOT NULL`, `lon REAL NOT NULL` columns + B-tree bbox + exact Python Haversine (`±500m` dedupe) |
| `JSONB` | `TEXT` JSON (validated via Pydantic v2 & SQLite `json_valid()` CHECK) |
| `UUID` / `TIMESTAMPTZ` | `TEXT` (UUID4 string / ISO-8601 UTC string) |
| `BIGSERIAL` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `SELECT ... FOR UPDATE` (atomic reveal) | `BEGIN IMMEDIATE` write lock + conditional `UPDATE ... WHERE reveal_state='COMMITTED' AND reveal_tries < 5` checking `rowcount == 1` |

---

## 6. Migrations Strategy
- **Tool:** **Alembic** (`migrations/versions/`), linear revision history (no merge branches).
- **Backward Compatibility:** Expand → migrate → contract for zero-downtime v1 upgrades (add nullable columns first; backfill; drop old columns only in next release).
- **Seed Isolation:** Synthetic district seed lives in `scripts/seed_odisha.py` (never inside Alembic migrations) and sets `is_simulated_seed = TRUE` for live bed/CT/queue flags.
- **Immutability Guard (Prod):** `REVOKE UPDATE, DELETE ON audit_events FROM app_user;` — PostgreSQL role grants prevent app-layer mutation of `E-04`.
