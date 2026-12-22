# ARCHITECTURE — RAHAT-SETU v2.1
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Suraj Saggam & Rishabh Shah** · Status: **Baseline v1.0** · Last updated: **2026-12-23**
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [TECH_STACK](TECH_STACK.md) · [DATA_MODEL](DATA_MODEL.md) · [API_SPEC](API_SPEC.md) · [INTEGRATIONS](INTEGRATIONS.md) · [ADR-0001](adr/ADR-0001-dual-ingress-2g-and-pwa.md) · [ADR-0003](adr/ADR-0003-non-mdsw-deterministic-etdc.md)

---

## 1. Architectural Thesis & MVP vs Production Boundary

**RAHAT-SETU v2.1** (*Bridge to Relief*) is a **non-diagnostic emergency logistics bridge** (`mdsw_boundary: logistics_only`, outside `CDSCO/MD/GD/MDSW/01/2026`). Rather than inventing another standalone citizen app, roadside sensor, or hospital registry, it connects India's already-funded emergency rails — `108` EMRI dispatch, `~789` GJAY-empanelled private hospitals opened under Odisha's **10 Dec 2026 `108` SOP**, 24×7 `Arogya Mitra` (PMAM) desks, `PM-RAHAT` (`₹1.5L / 7d` cashless), `eDAR` (`24h/48h` police SLA), and `Rah-Veer` (`₹25k` PFMS payout) — over a **dual-ingress, `<160B` GSM-7 safe** wire protocol (`RS2`).

| Dimension | MVP (Hackathon — 95.5h) | v1 (Production — 90-Day Pilot) | v2 (Phase-2 Expansion) |
|---|---|---|---|
| **Ingress** | Local webhook simulator + `<50 KB` pre-cached React PWA (`F-01`, `F-03`) | Exotel DLT trunk + `112` / Android ELS feed + QR-distributed PWA | `BIPAD-MESH` 865 MHz LoRa mileposts (`F-18`) |
| **Database** | SQLite `3.46+` WAL (zero-config local file, Haversine fallback) | AWS RDS PostgreSQL `16–18` (PG `19.0` compatible) + PostGIS `3.7.0` | Multi-AZ HA + read replica across 30 districts |
| **Routing (`M-01`)** | Deterministic `ETDC` over seeded Sundargarh/Khordha matrix | Self-hosted OSRM `5.x` + historical monsoon/truck speed profiles | `NAADI-108` black-spot pre-positioning (`F-16`) |
| **Gov Interop** | Schema-validated JSON export (`FHIR R4`, `eDAR`, `TMS 2.0`) | Authorised NIC `eDAR` / NHA `TMS 2.0` / ABDM HFR/ABHA APIs | State PFMS + DigiLocker `Rah-Veer` auto-disbursement |
| **Audit Ledger** | SQLite hash chain + Python verifier CLI (`F-14`) | PostgreSQL append-only + S3 Object Lock WORM (`ap-south-1`, 180d) | External STQC/NIC SIEM federation |
| **Odia ASR (`M-02`)** | Optional Bhashini adapter + noisy-WER test bench (`F-13`) | Online-only Dhruva WSS/REST with `<6s` 4-tap icon fallback | Edge quantized Indic ASR evaluation |
| **Volunteer Ring** | Not implemented (seam documented) | Not in pilot core | `Bipad Bandhu` + `30k Project Rakshak` ring (`F-17`) |

---

## 2. C4 Level 1 — System Context Diagram

```mermaid
flowchart TB
    subgraph Users["Human Actors (P-01 to P-06)"]
        BYS["P-01 Bystander\n(2G keypad / Odia IVR / Rakshak PWA)"]
        VIC["P-02 Victim & Family\n(receives Odia SMS Care Card)"]
        EMT["P-03 108 EMRI Paramedic\n(tablet / mobile web)"]
        PMAM["P-04 Arogya Mitra (PMAM)\n(existing 24x7 desk)"]
        DOC["P-05 ER Trauma Physician\n(non-diagnostic pre-arrival notice)"]
        PSI["P-06 Police Station SI\n(eDAR portal officer)"]
    end

    RS["RAHAT-SETU v2.1\nLogistics & SLA Bridge\n(Non-MDSW · Dual Ingress · Commit-Reveal)"]

    subgraph External["External India & Odisha Systems"]
        TEL["Exotel / TRAI DLT SMS & IVR\n+ 112 Android ELS"]
        DIGI["DIGIPIN Spec v1\n(4m x 4m local codec, Apache 2.0)"]
        BH["Bhashini Dhruva ASR\n(Optional online-only Odia 'or')"]
        OSRM["OSRM 5.x / OSM Overpass\n(Road ETA & hospital seed)"]
        ABDM["ABDM / NRCeS FHIR R4\n(HFR ID, Temp-UUID -> ABHA)"]
        EDAR["MoRTH eDAR / iRAD\n(24h/48h Police Auth)"]
        TMS["NHA TMS 2.0 / PM-RAHAT\n(Rs 1.5L/7d cashless pre-auth)"]
        SHAS["SHAS / CGRMS 14555\n(GJAY CT:DOWN audit log)"]
    end

    BYS -->|"Missed call / 3-key IVR / RS2 38B SMS / PWA"| RS
    RS -->|"Odia SMS Care Card (F-15)"| VIC
    RS -->|"Best CT-ready hospital + SKIP line"| EMT
    EMT -->|"2s drop-off check + PIN reveal (TLS)"| RS
    RS -->|"90s/180s ACK alert + pre-filled draft"| PMAM
    PMAM -->|"1-tap ACCEPT/DECLINE + 4h pulse"| RS
    RS -->|"M/H/B/U logistics alert (no diagnosis)"| DOC
    RS -->|"Pre-filled eDAR row + T-6h SL SMS"| PSI
    PSI -->|"Authenticate (24h/48h)"| RS

    TEL <-->|"DLT webhooks / GSM-7 <160B"| RS
    RS --- DIGI
    RS -.->|"Optional M-02"| BH
    RS <-->|"Matrix / ETA"| OSRM
    RS -->|"JSON Bundle (API-09)"| ABDM
    RS <-->|"Draft / Auth (v1)"| EDAR
    RS -->|"Pre-auth draft (v1)"| TMS
    RS -->|"Decline / Turn-away log (F-10)"| SHAS
```

---

## 3. C4 Level 2 — Container Diagram

```mermaid
flowchart LR
    subgraph Clients["Edge / Client Layer"]
        KEY["2G Keypad Phone\n(No App, GSM-7 / DTMF)"]
        PWA["Rakshak Field PWA\n(React 19.3.1, Vite 8.4.5, <50 KB gz,\nService Worker + Offline Queue)"]
        OPS["3-View Ops Console\n(Split-Screen Race · PMAM Desk · SI Clock)\n(React 19.3.1 + Tailwind 4.3.5 + MapLibre GL)"]
    end

    subgraph Ingress["Gateway & Edge (ap-south-1 / Local)"]
        TELGW["Telecom / SMS Gateway\n(In-memory PIN strip + K_srv pepper\n+ mTLS forwarder + token bucket)"]
        CADDY["TLS Reverse Proxy\n(Nginx / Caddy, TLS 1.3, HSTS)"]
    end

    subgraph Core["RAHAT-SETU API Core (Python 3.12 · FastAPI 0.168.x)"]
        API["REST API Server (/v2)\n(API-01..API-12, OpenAPI 3.1,\nIdempotency-Key + RBAC middleware)"]
        SCHED["SLA & Cascade Worker\n(90s web / 180s SMS ACK cascade,\n4h pulse decay, T-6h eDAR nudge)"]
        SIM["Monte Carlo CLI (F-12)\n(N=1,000 discrete-event bench,\nRule 02 failure sweeps)"]
    end

    subgraph Data["Persistence & Routing"]
        DB[("MVP: SQLite 3.46+ (WAL)\nProd: RDS PG 16-18 / PG 19.0\n+ PostGIS 3.7.0 (E-01..E-10)")]
        OSRMC["OSRM 5.x Engine\n(Odisha extract; Haversine fallback)"]
        WORM[("Prod: S3 Object Lock WORM\n(180d CERT-In audit mirror)")]
    end

    KEY -->|"DTMF / 2G-TXT (38B)"| TELGW
    TELGW -->|"CR frame (80B) + mTLS"| API
    PWA -->|"Mode B commit (HTTPS / sms: fallback)"| CADDY
    OPS -->|"JWT (PMAM / EMT / SI)"| CADDY
    CADDY --> API
    API <--> DB
    API <--> OSRMC
    API <--> SCHED
    SCHED --> DB
    SCHED -->|"SL (62B) / ACK SMS"| TELGW
    API -.->|"Daily sealed digest (v1)"| WORM
    SIM -->|"Writes E-10 sim_runs"| DB
```

**Container Runtime Notes:**
- **MVP (Hackathon):** Single host (`localhost:8000` FastAPI + `localhost:5173` Vite or static build served by FastAPI), SQLite `3.46+` in WAL mode (`PRAGMA foreign_keys = ON;`), in-process `asyncio` scheduler replacing external worker queue, local Haversine/corridor-speed matrix replacing Dockerized OSRM when offline.
- **v1 (Production):** Single EC2 `t3.small` (pilot) or ECS/ASG behind ALB + RDS PostgreSQL `16–18` `db.t3.small` (`ap-south-1` Mumbai), Redis/SQS optional only above `>50` districts (avoided in pilot to keep ₹3.56L/yr footprint per [TECH_STACK](TECH_STACK.md)).

---

## 4. C4 Level 3 — API Core Component Diagram

```mermaid
flowchart TB
    subgraph FastAPI["FastAPI 0.168.x Application (app/)"]
        MW["Middleware Stack\nRequest-ID · Rate Limit · Idempotency-Key ·\nPII Redaction Logger · RBAC/mTLS Auth"]

        subgraph Routers["HTTP Routers (/v2)"]
            R_INC["incidents.py\n(API-01, API-06, API-07)"]
            R_SMS["sms.py\n(API-02)"]
            R_RT["routing.py\n(API-03)"]
            R_HP["hospitals.py\n(API-04, API-05, API-11)"]
            R_ED["edar_fhir.py\n(API-08, API-09)"]
            R_AU["audit_health.py\n(API-10, API-12)"]
        end

        subgraph Domain["Pure Domain Services (Zero HTTP Coupling)"]
            CODEC["sms_codec.py\n(RS2 CR/2G-TXT/RV-SMS/AK/SL\nGSM-7 validator)"]
            CRYPTO["commit_reveal.py\n(Mode A K_srv + Mode B salt_64b\natomic tries<=5 + msisdn_hmac)"]
            DIGI["digipin_codec.py\n(INDIAPOST-gov/digipin spec v1\n4m x 4m encode/decode)"]
            ETDC["router.py (M-01)\n(Capability gate + Dec 2026\n108 transfer-ban penalty)"]
            FRESH["freshness.py\n(4h TTL decay + trust score)"]
            MIST["mist_normalizer.py (M-03)\n(Optional rule-based tags)"]
            EXP["fhir_edar_export.py\n(NRCeS FHIR R4 + eDAR + TMS 2.0)"]
            CHAIN["audit_chain.py\n(SHA-256 prev_hash ledger\n+ integrity verifier)"]
        end

        subgraph Adapters["External Adapters (Swappable Mock <-> Live)"]
            A_TEL["telecom_adapter.py\n(Sim | Exotel DLT)"]
            A_OSRM["osrm_adapter.py\n(Matrix | OSRM 5.x)"]
            A_BH["bhashini_adapter.py\n(Mock/Off | Dhruva 'or')"]
        end

        REPO["Repository Layer\n(SQLAlchemy 2.x / parameterized SQL\nSQLite 3.46+ & PG 16-19/PostGIS 3.7)"]
    end

    MW --> Routers
    R_SMS --> CODEC
    R_SMS --> CRYPTO
    R_INC --> CRYPTO
    R_INC --> DIGI
    R_INC --> MIST
    R_RT --> ETDC
    R_RT --> FRESH
    R_HP --> FRESH
    R_ED --> EXP
    R_AU --> CHAIN
    Domain --> REPO
    Domain --> CHAIN
    R_SMS --> A_TEL
    ETDC --> A_OSRM
    MIST -.-> A_BH
```

---

## 5. Key Sequence Diagrams

### 5.1 Flow A — 2G Bystander Trigger → Commit → Capability-Gated `ETDC` → `Arogya Mitra` ACK (`F-01`, `F-02`, `F-04`, `F-05`, `F-06`, `F-15`)

```mermaid
sequenceDiagram
    autonumber
    actor R as P-01 Ramesh (2G Keypad)
    participant GW as Exotel / DLT Gateway
    participant API as RAHAT-SETU /v2
    participant DB as DB (E-01..E-08)
    participant EMT as P-03 108 Paramedic
    participant PMAM as P-04 Arogya Mitra (JP Hosp)
    actor F as P-02 Victim Family

    R->>GW: Missed call / Odia IVR (keys 1,2,3) or 2G-TXT (38B)
    Note over GW: Pins cell sector; mints PIN 849217 (IVR)<br/>Computes H = SHA-256(K_srv||MSISDN||geo||ts||PIN)<br/>Computes msisdn_hmac = HMAC(K_vel, MSISDN)<br/>STRIPS raw PIN & MSISDN from memory!
    GW-->>R: Voice/SMS receipt: "PIN 849217 (MV Act s.134A protected)"
    GW->>API: POST /v2/incidents/commit (mTLS, Idempotency-Key, 80B CR frame H[0:24])
    API->>DB: Insert E-01 (COMMITTED), E-05 (pending), E-04 (genesis hash)
    API->>API: DIGIPIN encode 21.8832,84.9381 -> 2M2-KC6-K2TM
    API->>DB: Dedupe check (+/-500m, +/-15min) & load E-02 hospitals
    API->>API: M-01 ETDC rank: CHC Lahunipara 146m (REJECT) vs RGH 126m vs JP 81m (WINNER)
    API->>DB: Insert E-03 dispatch_offers (OFFERED, JP Hosp)
    API->>PMAM: Push desk alert (M2,H0,B1,U1 — 90s web SLA timer)
    PMAM->>API: POST /v2/hospitals/JPRKL01/ack (ACCEPT, CT:Y, IC:4, OT:Y, GJ:Y, PK:Y)
    Note over PMAM,API: AK frame 65B (delta 90s = 0x6b2ab64a - 0x6b2ab5f0)
    API->>DB: Update E-03=ACCEPTED, E-02 pulse, append E-04 hash-chain event
    API-->>EMT: Dispatch card: "SKIP CHC Lahunipara (No CT). -> JP Hospital (81m ETDC, ACK)"
    API->>GW: Send Odia Care-Location SMS (F-15)
    GW-->>F: Odia SMS naming JP Hospital, Dandiapali, Rourkela + Temp Case ID
    alt PMAM misses 90s web ACK
        API->>GW: Cascade SMS (180s SLA) -> else 10s IVR confirm / auto-offer Backup #2 (RGH)
    end
```

### 5.2 Flow B — Hospital Arrival → Single-Use Commit-Reveal → Zero-Biometric Draft → `24h/48h eDAR` SLA (`F-04`, `F-07`, `F-08`, `F-09`, `F-10`)

```mermaid
sequenceDiagram
    autonumber
    actor EMT as P-03 Paramedic
    actor PMAM as P-04 Arogya Mitra
    participant API as RAHAT-SETU /v2
    participant DB as DB (E-01, E-04..E-07)
    actor PSI as P-06 SI Biswal (Lahunipara PS)
    participant EXP as FHIR R4 / eDAR / TMS 2.0

    EMT->>API: POST /v2/incidents/{id}/verify-dropoff (ct_worked=true, turned_away=false)
    API->>DB: Insert E-06; if turned_away=true -> reroute + log SHAS/CGRMS 14555
    PMAM->>API: POST /v2/incidents/{id}/reveal (TLS desk primary, PIN 849217)
    API->>DB: BEGIN ATOMIC TX: lock row E-01, check reveal_state='COMMITTED' AND reveal_tries<5
    API->>API: Recompute H = SHA-256(K_srv||...||849217) & constant-time compare
    alt Valid PIN & year_seq <= 5
        API->>DB: Set reveal_state='REVEALED', E-05 dec_status='PENDING_DEC', sla_due_at=now()+48h (RED) / +24h (AMBER)
        API->>DB: Append E-04 audit_events (REVEAL_VERIFIED)
        API-->>PMAM: 200 OK (Zero-Biometric Temp-UUID issued; PM-RAHAT Day 1 unlocked)
    else Invalid PIN
        API->>DB: Increment reveal_tries; if ==5 set reveal_state='LOCKED'
        API-->>PMAM: 403 ERR_REVEAL_MISMATCH (or 423 ERR_REVEAL_LOCKED)
    end
    API->>EXP: GET /v2/fhir/{id}/bundle (Composition + Location + Temp-UUID + Provenance)
    Note over API,PSI: At T-6h before sla_due_at, worker dispatches 62B SL SMS to Lahunipara PS
    API->>PSI: RS2|SL|OD-SNG-26-08841|PS:LAHN|LV:RED|REM:06H|EDAR:PEND|AUTH:1
    PSI->>API: POST /v2/edar/{id}/authenticate (SI SSO JWT, 2-min scene check)
    API->>DB: Set edar_status='AUTHENTICATED', update E-07 & E-05, append E-04
    API-->>EXP: Release PM-RAHAT Days 2-7 & queue Rah-Veer Rs 25k PFMS review (DEC)
```

---

## 6. Data Flow & Trust Boundaries

1. **Untrusted Edge (Public 2G / PWA / SMSC):** Only minimal ASCII fields cross inbound. Raw MSISDN and 6-digit PIN **terminate inside the telecom gateway / TLS session**; neither plaintext MSISDN nor raw PIN is persisted in `incidents`, `dispatch_offers`, `audit_events`, ER alerts, or police `eDAR` packets.
2. **Core Trust Zone (FastAPI + DB):** Holds `K_srv` (commit pepper) and `K_vel` (velocity HMAC key) in KMS/Secrets Manager (v1) or `.env` (MVP synthetic data only). Uses `hmac.compare_digest` for hash comparisons and append-only `prev_hash` chaining on `E-04`.
3. **Minimized Export Zone (`FHIR R4` / `eDAR` / `TMS 2.0`):** `commit_hash` and `msisdn_hmac` are **excluded** from `FHIR R4` clinical bundles (`DPDP` data minimization). Helper identity reaches only the District Level Appraisal/DEC + PFMS workflow post-authentication.

---

## 7. Deployment View

| Layer | MVP (Hackathon Demo — Zero Internet Safe) | v1 (Pilot — AWS Mumbai `ap-south-1` / NIC MeghRaj) |
|---|---|---|
| **Compute** | Local laptop (`uvicorn` + Vite static dist) | EC2 `t3.small` (1-dist pilot); ASG + ALB (30-dist state) |
| **Database** | SQLite `3.46+` (`./data/rahat_setu.db`, WAL) | RDS PostgreSQL `16–18` (`db.t3.small`, Multi-AZ at state scale) + PostGIS `3.7.0` |
| **Secrets** | `.env` (gitignored, fake test keys) | AWS Secrets Manager + KMS CMK (`ap-south-1`), 90d rotation |
| **Logs & Audit** | Rotating local JSONL + SQLite `E-04` | CloudWatch (180d `CERT-In`) + S3 Object Lock WORM archive |
| **DNS / TLS** | `localhost` HTTP (PWA via localhost secure ctx) | Route 53 + ACM TLS 1.3 + CloudFront (optional static PWA) |
| **Routing** | Pre-computed road matrix + Haversine fallback | Sidecar OSRM `5.x` container (`odisha-latest.osm.pbf`) |

---

## 8. Scalability, Offline/Sync & Failure Modes

### 8.1 Scalability Approach
Odisha recorded `12,782` crashes in 2025 (**~35 crashes/day statewide**, peak ~6–10/hr during monsoon/festival evenings). Even at `10×` burst (`~100 crashes/hr`, `~500` SMS/API calls/min), a single FastAPI worker + `db.t3.small` PostgreSQL sustains `<100 ms` p95 with `>90%` headroom. Horizontal scaling is stateless: API nodes share PostgreSQL advisory/row locks (for atomic `reveal_state` transitions) and `idempotency_keys` table; no sticky sessions required.

### 8.2 Offline & Sync Strategy
- **Bystander (`P-01`):** Native `sms:` URI scheme delegates queuing to the mobile OS SMSC outbox when signal drops to 0 bars (retries automatically upon catching 2G).
- **Repeat `Rakshak` / EMT (`P-03`):** `<50 KB` gzipped PWA caches static shell + `DIGIPIN` encoder + local district hospital snapshot in Service Worker + IndexedDB. Pending commits queue locally with a deterministic `Idempotency-Key` (`UUIDv4`) and drain via `POST /v2/incidents/commit` upon reconnection; if offline `>30s`, offers 1-tap `sms:` fallback (`2G-TXT` 38 B).
- **Ops Console (`P-04`, `P-06`):** Optimistic local clock continues counting down `24h/48h` `eDAR` SLA from cached `sla_due_at` UTC epoch during brief WAN blips; warns with amber banner if WebSocket/poll age `>60s`.

### 8.3 Failure Modes & Graceful Degradation (`Rule 02` Aligned)
| Failure Mode | Risk ID | Trigger | System Behaviour & Recovery |
|---|---|---|---|
| **Stale Hospital Pulse (`>4h`)** | `R-01` | 2 AM shift forgets heartbeat | Trust weight decays linearly after `4h` (`freshness_factor`); triggers 10s IVR confirm before locking dispatch; benchmarked at `0% / 20% / 40%` stale rates in `F-12`. |
| **Zero-Bar Forest/Ghat Dead Zone** | `R-02` | Koraput/Koida/Bonai ghat | OS SMS outbox queues `2G-TXT`; v2 roadmap = `BIPAD-MESH` 865 MHz LoRa milepost (`F-18`). |
| **Noisy Highway Odia ASR** | `R-06` | `IndicConformer` WER 15–45% | Online-only optional enhancement (`F-13`); failure/low confidence drops cleanly to **4-tap icon UI (`<6s`)**. |
| **Hospital Gate Refusal / `CT:DOWN`** | `R-03`, `R-07` | Private facility turns ambulance away | Paramedic logs `turned_away=true` (`API-07`) → instant re-rank to Backup #2 + immutable `E-06` log feeding SHAS/CGRMS `14555` audit. |
| **OSRM Unreachable / Crash** | `R-01` | Container restart or timeout `>500 ms` | Automatic circuit-breaker fallback to cached corridor matrix + Haversine × tortuosity (`1.32×` plains / `1.58×` ghat). |
| **SMS / DLT Webhook Flood** | `R-08` | Bot or duplicate retries | Token bucket per source HMAC + carrier DLT cap + `Idempotency-Key` deduplication. |
| **SMSC Logs Raw PIN** | `R-11` | Carrier stores SMS body | TLS desk primary for reveal; `RV-SMS` carries zero MSISDN; gateway strips PIN in memory (`ADR-0002`). |

---

## 9. Key Architectural Trade-Offs & Linked ADRs

| Decision | Trade-Off Accepted | ADR |
|---|---|---|
| **Dual Ingress (2G + `<50 KB` PWA)** | Slightly more ingress parsing code to guarantee zero-smartphone cold-start coverage | [ADR-0001](adr/ADR-0001-dual-ingress-2g-and-pwa.md) |
| **Dual-Mode `SHA-256` Commit-Reveal** | Extra gateway pepper step & 1-time desk entry in exchange for stopping insider hijack | [ADR-0002](adr/ADR-0002-hash-commit-reveal-rahveer.md) |
| **Deterministic Non-ML `ETDC` (`M-01`)** | Sacrifices black-box ML "buzz" to stay 100% auditable & outside `CDSCO` MDSW regulation | [ADR-0003](adr/ADR-0003-non-mdsw-deterministic-etdc.md) |
| **SQLite `3.46+` MVP / PG+PostGIS Prod** | Thin dialect abstraction layer for spatial queries; wins zero-config offline demo reliability | [ADR-0004](adr/ADR-0004-sqlite-mvp-postgres-postgis-prod.md) |
| **Reuse Existing `Arogya Mitra` Desk** | Relies on PMAM shift discipline (`4h` pulse); avoids impossible ER-nurse workflow change | [ADR-0005](adr/ADR-0005-arogya-mitra-existing-desk.md) |
| **Zero-Biometric `Temp-UUID → ABHA`** | Defers Aadhaar/ABHA KYC until stabilisation; prevents fatal gate refusal on unconscious victims | [ADR-0006](adr/ADR-0006-zero-biometric-arrival-temp-uuid.md) |
