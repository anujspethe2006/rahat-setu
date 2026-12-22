# TECH_STACK — RAHAT-SETU v2.1
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Suraj Saggam & Rishabh Shah** · Status: **Baseline v1.0** · Last updated: **2026-12-23**
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [ARCHITECTURE](ARCHITECTURE.md) · [ADR-0004](adr/ADR-0004-sqlite-mvp-postgres-postgis-prod.md)

---

## 1. Selection Philosophy (Karpathy Rule: Simplest Stack That Survives 2 AM on NH-143)

Every dependency in **RAHAT-SETU v2.1** was verified as stable in **December 2026** and chosen against four gates:
1. **Zero citizen install / zero exotic hardware** (must run on a `₹1,200` 2G keypad phone and a low-RAM Android browser).
2. **Offline-safe hackathon reproducibility** (fresh clone → one command → zero internet required per demo Rule 03).
3. **Permissive open-source or sovereign Indian public rail** (no proprietary lock-in; India `ap-south-1` / NIC MeghRaj ready).
4. **Minimum ops burden per district** (keeps 1-district pilot at **`₹3.56L/yr`** and 30-district state at **`₹50.45L/yr`**).

---

## 2. Full Stack Matrix

| Layer | Choice | Version (Dec 2026) | Why Chosen | Alternatives Rejected | Licence | MVP / Prod |
|---|---|---|---|---|---|---|
| **Language (API / Sim)** | Python | `3.11+` (`3.12` rec.) | Shares single runtime across FastAPI, `digipinpy`, `audit_chain`, and `N=1,000` SciPy/NumPy Monte Carlo (`F-12`) | Node.js/TS (splits sim stack), Go (slower 95h prototyping & weaker scientific libs) | PSF | Both |
| **Backend Framework** | FastAPI + Pydantic v2 + Uvicorn | `0.168.x` | Native async I/O, strict typed schemas, auto-generated **OpenAPI 3.1** matching `api/openapi.yaml`, fast test client | Django (heavier, slower JSON micro-API), Flask (no native typing/OpenAPI 3.1) | MIT | Both |
| **Frontend / Ops Console** | React + TypeScript | `19.3.1` / `5.x` | Mature ecosystem for 3-view console (`Race`, `PMAM Desk`, `SI SLA`), strict DTO typing against OpenAPI | Next.js (unneeded SSR for static/local PWA), Svelte (team already faster in React) | MIT | Both |
| **Build Tool** | Vite (Rolldown bundler) | `8.4.5` | Sub-second HMR and tiny tree-shaken bundle required to hit `<50 KB` gzipped Field PWA (`F-03`) | Webpack (slow, larger bundle), Create React App (deprecated) | MIT | Both |
| **Styling** | Tailwind CSS | `4.3.5` | CSS-first `@theme` tokens matching CoERS palette; zero runtime CSS-in-JS overhead on low-end Android | MUI / AntD (bloats PWA past `<50 KB` budget) | MIT | Both |
| **Field PWA Offline** | Service Worker + IndexedDB (`idb`) | Web Standard | Caches shell + `DIGIPIN` encoder + hospital seed offline; queues `Idempotency-Key` commits | Native Kotlin/Flutter app (violates zero-install cold-start rule) | W3C / ISC | Both |
| **Maps & Visuals** | MapLibre GL JS | `4.x` | Open-source WebGL vector tiles; runs offline with local GeoJSON corridor extracts for NH-143 & NH-16 | Google Maps JS SDK (billing key + no offline vector tiles + ToS caching limits) | BSD-3 | Both |
| **Road Routing** | OSRM (`osrm-backend`) + Haversine/matrix fallback | `5.x` | Self-hostable on Odisha OSM extract (`₹0` per-query API cost); deterministic latency | Google Directions API (`₹` per route call + external dependency in rural outage) | BSD-2 | Matrix MVP / OSRM Prod |
| **Database (MVP)** | SQLite (WAL mode) | `3.46+` | Zero-config single-file DB for fresh-clone offline hackathon demos; supports `CHECK`, JSON1, `UNIQUE`, atomic TX | Requiring Docker Compose PostgreSQL for judges (higher local setup friction) | Public Domain | MVP |
| **Database (Prod)** | PostgreSQL + PostGIS | PG `16–19.0` (RDS `16–18` parity) · PostGIS `3.7.0` | ACID `SELECT ... FOR UPDATE` for single-use reveal; `GEOGRAPHY(POINT,4326)` GiST index for `±500m` dedupe & routing | MongoDB (weaker multi-row atomic TX/foreign keys for audit chain & SLA), DynamoDB (weak geospatial) | PostgreSQL / GPLv2 | v1 Prod |
| **ORM / Data Access** | SQLAlchemy `2.x` + Alembic | `2.x` | Parameterized queries (SQLi defence), clean SQLite ↔ PostgreSQL dialect switch, versioned migrations | Raw string SQL (injection risk), Prisma-py (less mature for PostGIS) | MIT | Both |
| **Geocoding** | `INDIAPOST-gov/digipin` / `digipinpy` | Spec v1 | Official India Post `4m × 4m` offline grid; deterministic, zero network call, Dak Bhawan verified (`39J-49L-L8T4`) | Plus Codes / what3words (what3words proprietary; Plus Codes lack India Post adoption) | Apache 2.0 | Both |
| **Cache / Queue (Pilot)** | In-process `asyncio` scheduler + PG table queue | Stdlib / PG | At `~35 crashes/day` Odisha-wide, an extra Redis/Kafka cluster wastes `₹` and adds failure surfaces | Redis / Celery / Kafka (overkill below 50 districts; optional v2 at national scale) | PSF / PG | Both (Redis v2) |
| **AI / Rules (`M-01`)** | Pure Python deterministic `ETDC` | In-house | Zero-hallucination, auditable, keeps system **100% outside `CDSCO/MD/GD/MDSW/01/2026`** | XGBoost/LLM clinical triage scorer (triggers `SaMD`/`MDSW` regulatory hold + unexplainable) | MIT (repo) | Both |
| **ASR (Optional `M-02`)** | Bhashini Dhruva API (`IndicConformer` Odia `or`) | Cloud REST/WSS | Sovereign Indian DPI for Odia speech; used **only** as optional online accelerator with `<6s` icon fallback | Whisper large self-hosted (needs GPU, spikes ₹/mo), paid GCP STT (cost & data residency) | Govt Open | Optional (`F-13`) |
| **Crypto / Auth** | Python `hashlib` / `hmac` + PyJWT (`RS256`) / mTLS | Stdlib / `2.x` | Constant-time `compare_digest`, peppered `SHA-256` (`K_srv`), `HMAC` velocity key (`K_vel`), short-lived JWTs | Custom crypto (forbidden), storing raw PIN/MSISDN hashes without pepper (brute-forceable) | PSF / MIT | Both |
| **Testing** | `pytest` + `Vitest` + `Playwright` | Latest stable (Dec 2026) | Unit + crypto tamper suite + GSM-7 byte check + UI E2E split-screen race | Manual clickthrough only (cannot regress `80/38/32/65/62B` or tamper tests) | MIT | Both |
| **Lint / Security Scan** | `Ruff` + `ESLint` + `pip-audit` + `npm audit` | Latest stable | Fast CI gates catching style, CVEs, and secret leaks before submission | Unchecked PRs | MIT / Apache | Both |
| **CI/CD** | GitHub Actions | Hosted Linux | Real YAML workflows under `.github/workflows/`; free for public repo | Jenkins (heavy self-hosted overhead) | Commercial Free | Both |
| **Observability** | `structlog` JSON + OpenTelemetry SDK + CloudWatch | Latest | PII-redacted structured logs; `CERT-In` 180-day retention; zero MSISDN/PIN in traces | Plaintext `print()` logs (leaks PII and breaks `CERT-In` audit) | MIT / Apache | Structlog MVP / OTel Prod |
| **Hosting (Prod)** | AWS Mumbai (`ap-south-1`) or NIC MeghRaj | EC2 `t3.small` + RDS `db.t3.small` | Full India data residency (`DPDP Act` + `CERT-In`), predictable `₹86,840/yr` pilot cost incl. 18% GST | US/EU regions (cross-border latency + compliance friction), EKS Kubernetes (overkill & costly) | Commercial / Govt | v1 Prod |
| **Object Audit Store** | AWS S3 Object Lock (WORM Compliance Mode) | `ap-south-1` | Tamper-evident 180d external seal for `E-04` hash-chain daily roots | Mutable disk logs only (insider wipe risk) | Commercial | v1 Prod |

---

## 3. India Digital Public Infrastructure (DPI) & Telecom Rails

| Rail | Role in `RAHAT-SETU v2.1` | MVP Mode | v1 Production Rail |
|---|---|---|---|
| **`DIGIPIN`** (Dept. of Posts / IIT-H / NRSC) | `4m × 4m` offline crash pin (`2M2-KC6-K2TM`) | Live local codec | Live local codec + Android ELS (`112`) |
| **TRAI DLT** (PE + Header + Templates) | Legal transactional GSM-7 SMS (`CR`, `RV-SMS`, `AK`, `SL`, Care Card) | Simulator codec | Registered PE (`₹5,900` incl. GST) + aggregator |
| **Exotel** (or Knowlarity / Airtel IQ) | Missed-call trigger + Odia 3-key IVR + inbound SMS webhook | Local HTTP webhook | `Believer` / `Influencer` plan (India PoPs) |
| **Bhashini** (MeitY Dhruva) | Optional Odia ASR (`M-02`, `sourceLanguage: "or"`) | Adapter + WER bench | Online-only Dhruva API |
| **ABDM / NRCeS `FHIR R4`** | `4.0.1` Composition/Encounter/Location/Patient (`Temp-UUID → ABHA`) | Schema-validated JSON | ABDM HFR/ABHA sandbox → prod |
| **MoRTH `eDAR` / `iRAD`** | Police crash authentication within `24h` / `48h` SLA | Pre-filled JSON + SI UI | Authorised NIC state API adapter |
| **NHA `TMS 2.0` / `PM-RAHAT`** | Cashless `₹1.5L / 7d` pre-auth draft + Day 2–7 unlock | Pre-filled draft JSON | Authorised NHA/SHA integration |
| **SHAS / CGRMS `14555`** | Automated audit log for `CT:DOWN` / gate turn-away | Local `E-06` export | Odisha SHAS grievance bridge |
| **OSM Overpass** | Seed real Sundargarh & Khordha facility coordinates | Static JSON seed (`SIMULATED_SEED` live flags) | Quarterly automated refresh + CDMO verification |

---

## 4. Sponsor / Hackathon Evaluation Alignment

No mandatory proprietary sponsor SDK is required by the `Road Safety Innovation Challenge & Hackathon 2027` (IIT Madras CoERS × PanIIT Odisha). All core components are **open-source, India-sovereign, and reproducible offline**. Where commercial services exist in production (AWS `ap-south-1`, Exotel), they sit behind thin adapters (`adapters/`) so **NIC MeghRaj** or any **Odisha State Data Centre** VM can swap in without modifying domain logic.
- **Note on `RDS PostgreSQL 19.0`:** PostgreSQL `19.0` is verified compatible with PostGIS `3.7.0` for self-hosted/MeghRaj deployments; as of Dec 2026, managed AWS RDS PostgreSQL parity is checked on `16–18`, so v1 DDL uses strictly `PG 16–19.0` portable syntax (no PG-19-only features).
