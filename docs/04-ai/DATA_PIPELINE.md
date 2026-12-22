# DATA_PIPELINE — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (Data & Sim Lead, Team Savyasachi)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [DATA_MODEL](../03-engineering/DATA_MODEL.md) · [AI_EVALS](AI_EVALS.md) · [ENVIRONMENT_SETUP](../03-engineering/ENVIRONMENT_SETUP.md) · [PRIVACY](../06-security-compliance/PRIVACY.md)

---

## 1. Architecture Summary: No Vector Store / No RAG in MVP

**Why RAG and Vector Databases are intentionally EXCLUDED from MVP:**
- Trauma routing (`M-01`) and hospital capability checks (`E-02`) require **exact relational + geospatial constraints** (`has_ct_24x7 = true`, `ST_DWithin(500m)`, `last_pulse_at > now() - 4h`), NOT approximate cosine-similarity chunk retrieval! A hallucinated or stale retrieved chunk could send a head-injury victim to a CT-less CHC.
- **No embeddings, no Pinecone/Chroma/pgvector in MVP.** *(Phase-2 optional seam: read-only SOP Q&A assistant for `Arogya Mitra` clerks querying Odisha `108` SOP / `PM-RAHAT` PDFs via `pgvector` — strictly informational, never on the dispatch path.)*

```mermaid
flowchart LR
    OSM["OSM Overpass API
(ODbL coords)"] --> ING["scripts/fetch_hospitals.py"]
    GOV["Public SHAS/GJAY & PM-JAY
Hospital Lists (PDF/Web)"] --> ING
    SIM["Synthetic Overlay Generator
(SIMULATED_SEED beds/CT queues)"] --> MERGE["clean_and_dedupe.py
+ DIGIPIN + Campus Check"]
    ING --> MERGE
    MERGE --> SEED["data/seed/hospitals_odisha.json
(with source_tag per field!)"]
    SEED --> DB["SQLite 3.46+ (MVP) /
PG 16-18 + PostGIS 3.7 (Prod)"]
    OSRM["OSM Odisha Extract
-> OSRM 5.x (ODbL)"] --> MAT["data/seed/corridor_matrix.json"]
    MAT --> DB
```

---

## 2. Authoritative Data Sources, Links & Licences

| Source | What We Pull | Access / URL | Licence / Legal Basis | Provenance Tag |
|---|---|---|---|---|
| **OpenStreetMap Overpass API** | Hospital / clinic coordinates, names, road network for Sundargarh & Khordha | `https://overpass-api.de/api/interpreter` (`https://www.openstreetmap.org`) | **`ODbL 1.0`** (attribution required in UI/README) | `OSM_VERIFIED` |
| **SHAS Odisha / GJAY & AB-PMJAY Empanelled Registry** | Public list of empanelled private hospitals (~789–790 statewide under 10 Dec 2026 `108` SOP) + HFR codes | Public portals: `https://bsky.odisha.gov.in` / `https://hospitals.pmjay.gov.in` *(manual/public verification of top 15–25 pilot sites)* | Open government public notice | `GOV_REGISTRY` |
| **MoRTH *Road Accidents in India* (2024 & 2025)** | National (`5,03,945` / `1,84,769`, severity `36.7`) & Odisha (`12,782` / `6,483`, severity `50.7`, 2W `48.1%`) stats | `https://morth.nic.in` (official annual report, mid-Dec 2026 release) | Govt. Open Report (cite source) | `OFFICIAL_STATS` |
| **Odisha Transport Dept / Assembly Replies** | Sundargarh & Khordha district crash/fatality calibration (`EV-01`) | Public Odisha Assembly / Transport Dept releases *(see reconciliation warning below!)* | Govt. Public Record | `OFFICIAL_STATS` |
| **India Post `DIGIPIN` Spec v1** | Official 4m×4m grid algorithm + Dak Bhawan test vector `39J-49L-L8T4` | `https://github.com/INDIAPOST-gov/digipin` | **`Apache 2.0`** | `SPEC_VERIFIED` |
| **Geofabrik Odisha OSM Extract (`OSRM`)** | Road graph for realistic ALS travel-time matrix (`NH-143`, `NH-16`) | `https://download.geofabrik.de/asia/india/eastern-zone.html` | **`ODbL 1.0`** | `OSM_VERIFIED` |
| **Simulated Operational Telemetry** | Initial `ct_queue_min`, `icu_free`, `last_pulse_at`, `trauma_team` standby flags, simulated `PM-RAHAT` cases | Generated locally by `scripts/seed_hospitals.py` | Internal synthetic (zero PII!) | **`SIMULATED_SEED`** |

> [!WARNING]
> **District Statistic Reconciliation Flag (from [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)):**
> Sundargarh shows **`2024: 902 crashes / 521 deaths; 2023–25 cumulative: 1,515 deaths`** (Dept data) alongside an **`2025 Assembly district reply: 622 / 394`**. **Action required before live pilot (Owner: Suraj Saggam / Rishabh Shah, Q1 2027):** reconcile reporting-window differences with CDMO / Odisha Police `eDAR` district desk rather than mixing figures in one chart!

---

## 3. Ingestion, Cleaning & Deduplication Pipeline

### 3.1 Step 1 — OSM Overpass Query (`scripts/fetch_hospitals.py`)
```overpassql
[out:json][timeout:60];
(
  area["name"="Sundargarh"]["boundary"="administrative"]->.sng;
  area["name"="Khordha"]["boundary"="administrative"]->.khr;
);
(
  nwr["amenity"="hospital"](area.sng);
  nwr["amenity"="hospital"](area.khr);
  nwr["healthcare"="hospital"](area.sng);
  nwr["healthcare"="hospital"](area.khr);
);
out center tags;
```
- Extracts `name`, `lat/lon` (`center` for polygons), `operator:type`, `emergency`, `addr:*`.
- Offline fallback: committed `data/seed/hospitals_odisha.json` ships in the repo so judges never depend on Overpass availability (`Rule 03`).

### 3.2 Step 2 — Cleaning, Normalization & Deduplication (`clean_and_dedupe.py`)
1. **Coordinate Sanity:** Reject records outside Sundargarh/Khordha bounding boxes (`lat ∈ [19.8, 22.6]`, `lon ∈ [83.5, 86.2]`).
2. **Campus / Duplicate Merging (Critical for NH-143!):**
   - Example from blueprint: **RGH & Hi-Tech Campus, Rourkela** share the same complex — fuzzy-name + `<250 m` spatial clustering merges duplicate OSM nodes/ways into one distinct facility record (`RGHRK01`) so `M-01` never artificially shows the same building twice as "Backup #1 and Backup #2"!
3. **`DIGIPIN` Enrichment:** Compute `CHAR(10)` unhyphenated `digipin` (e.g. `2M2KC6K2TM`) via `digipin_util.py` (Apache 2.0) and verify round-trip error `≤ 4 m`.
4. **Facility Classification:** Tag `ownership ∈ {"GOVT", "GJAY_PVT", "TRUST"}` from `GOV_REGISTRY` cross-check; verify `gjay_empanelled` boolean.
5. **Road Matrix Build:** Compute pairwise drive times (`T_drive` in minutes) from corridor centroids (Rajamunda, Lahunipara, Bonai, Rourkela, Khordha, Jatni, Bhubaneswar) to all seeded hospitals via local OSRM `5.x` (`table` service) — falling back to `Haversine × 1.35 winding factor ÷ corridor speed` (flagged `routing_source="HAVERSINE_FALLBACK"`).

---

## 4. Mandatory `SIMULATED_SEED` Provenance Tagging (`Rule 02`, `R-09`)

Real live bed availability, 2 AM CT-scanner uptime, and queue minutes are **not publicly published via open API** in Odisha (`R-09`). Therefore **every hospital record enforces field-level provenance** — never blurring real coordinates with fake live telemetry:

```json
{
  "hospital_id": "JPRKL01",
  "name": "JP Hospital, Dandiapali, Rourkela",
  "district_code": "SNG",
  "ownership": "GJAY_PVT",
  "lat": 22.2123,
  "lon": 84.8491,
  "digipin": "2M3XXXXXXX",
  "provenance": {
    "coordinates": "OSM_VERIFIED",
    "gjay_empanelled": "GOV_REGISTRY",
    "has_ct_24x7": "PUBLIC_WEBSITE_UNVERIFIED_PILOT",
    "ct_queue_min": "SIMULATED_SEED",
    "icu_free": "SIMULATED_SEED",
    "last_pulse_at": "SIMULATED_SEED"
  },
  "data_notice": "Illustrative operational capacity for hackathon PoC; verify live via PMAM pulse in pilot."
}
```
*(Illustrative JSON schema example — exact verified `lat/lon`/`digipin` populated by `fetch_hospitals.py` into `data/seed/hospitals_odisha.json`, never hand-guessed in docs!)*

- **UI Enforcement:** `StatusBanner.tsx` reads `provenance` and displays the persistent **`SIMULATED_SEED`** amber pill whenever any dynamic field is synthetic.
- **API Enforcement:** `API-11` (`GET /v2/hospitals`) returns `provenance` on every row; `API-12` returns `data_mode: "SIMULATED_SEED_MIXED"` whenever seeded operational rows exist in DB.

---

## 5. Synthetic Test & Labeling Data (No Real PII)

| Dataset | Location | Size | How Created / Labelled | PII Present? |
|---|---|---|---|---|
| **NH-143 & NH-16 Hospital Seed** | `data/seed/hospitals_odisha.json` | Top `15–25` Sundargarh + Khordha facilities | OSM + public SHAS/PM-JAY + `SIMULATED_SEED` queues | **None** (public orgs only) |
| **Monte Carlo Crash Generator** | `services/sim/sim_benchmark.py` | `N=1,000` per sweep (`9,000` total) | Fixed RNG seed `20261226`, corridor sampling along NH-143/NH-16 | **None** (synthetic points) |
| **Odia MIST Eval Fixture** | `ai/asr_eval/mist_fixtures.jsonl` | `50` utterances | Hand-authored by Team Savyasachi; 2-person label agreement check | **None** |
| **Audio SNR Bench (Optional)** | Generated locally (gitignored `*.wav`) | `30–50` short clips | Volunteer/TTS Odia + public road-noise mix | **None** (never committed) |

---

## 6. Refresh Cadence & Data Lineage

| Artifact | MVP Cadence | v1 Pilot Cadence | Lineage Check |
|---|---|---|---|
| **Hospital Master (`E-02` coords/GJAY)** | Static snapshot (`2026-12-23`) | Monthly diff vs SHAS/GJAY & ABDM HFR | Git SHA + download timestamp + SHA-256 of raw dump |
| **Live CT / ICU / Queue (`API-05`)** | Seeded once on boot + demo clicks | **4h TTL shift pulse** from `Arogya Mitra` desk | `audit_events` hash-chained row per pulse (`F-14`) |
| **OSRM Corridor Road Graph** | Static cached matrix | Quarterly Geofabrik Odisha rebuild (pre-monsoon check!) | Geofabrik file date + matrix SHA-256 |
| **MoRTH / Odisha Crash Stats** | Mid-Dec 2026 release | Annual (or quarterly `eDAR` aggregate with Police MoU) | Report title + table/page citation + reconciliation note |
| **Incident & Audit Records (`E-01`, `E-04`)** | Local ephemeral SQLite | Real-time append-only; **`CERT-In` 180d log retention** + WORM S3 `ap-south-1` | `prev_hash` chain (`API-10`) |
