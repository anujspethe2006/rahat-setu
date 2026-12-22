# INTEGRATIONS — RAHAT-SETU v2.1
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah & Suraj Saggam** · Status: **Baseline v1.0** · Last updated: **2026-12-23**
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [TECH_STACK](TECH_STACK.md) · [API_SPEC](API_SPEC.md) · [ARCHITECTURE](ARCHITECTURE.md)

---

## 1. Integration Summary Matrix

All external dependencies sit behind swappable Python adapters in `backend/app/adapters/` so the **MVP (hackathon)** runs 100% offline with zero live credentials or unapproved writes to government portals. All `₹` costs include **18% GST** where applicable (`1 USD = ₹92.78`, Dec 2026 baseline).

| # | External System | Purpose | MVP Mode | v1 Auth | Failure Fallback | Est. Cost (1-Dist / 30-Dist per Yr) |
|---|---|---|---|---|---|---|
| 1 | **`DIGIPIN`** (India Post / NRSC / IIT-H) | `4m × 4m` offline crash pin (`2M2-KC6-K2TM`) | Live local codec | None (public spec) | Raw `lat,lon` | **`₹0`** (Apache 2.0) |
| 2 | **Android ELS (`112` ERSS)** | Carrier/device emergency location on `112` dial | Simulated payload | State `112` PSAP MoU / mTLS | Cell-sector + landmark IVR | **`₹0`** (Govt PSAP rail) |
| 3 | **TRAI DLT SMS** | Transactional `CR`/`RV-SMS`/`AK`/`SL`/Care Card | Local codec simulator | PE ID + Header + Template ID + API key | Queue retry + voice IVR | **`₹20,060`** / **`₹3,88,220`**\* |
| 4 | **Exotel** (IVR / Missed Call) | 2G missed-call + 3-key Odia IVR + inbound SMS | Local webhook simulator | API Key/Token + HMAC webhook | Direct `2G-TXT` (`38 B`) / `112` | **`₹25,744`** / **`₹1,19,715`** |
| 5 | **Bhashini Dhruva ASR** | Optional Odia (`or`) speech-to-tag (`M-02`) | Adapter + WER bench | `ULCA` / Dhruva API key | **4-tap icon UI (`<6s`)** | **`₹0`–`₹5,000`** (Govt free/tiered) |
| 6 | **ABDM / NRCeS `FHIR R4`** | `4.0.1` Bundle (`Temp-UUID → ABHA`, HFR ID) | Schema-validated JSON | ABDM Sandbox → OAuth2 client cert | Local PDF/JSON desk print | **`₹0`** (DPI) |
| 7 | **MoRTH `eDAR` / `iRAD`** | `24h/48h` police auth row (`F-09`) | Pre-filled JSON + SI UI | NIC state API / Parivahan SSO | Downloadable CSV/PDF for SI | **`₹0`** (NIC Govt) |
| 8 | **NHA `TMS 2.0` / `PM-RAHAT`** | Cashless `₹1.5L/7d` pre-auth draft | Pre-filled draft JSON | NHA/SHAS API / PMAM desk copy | Existing PMAM portal paste | **`₹0`** (Govt) |
| 9 | **SHAS / CGRMS `14555`** | `CT:DOWN` / gate-refusal grievance audit | Local `E-06` export | State SHAS webhook / MoU | Monthly CSV audit packet | **`₹0`** (Govt) |
| 10 | **OSRM `5.x` / OSM Overpass** | Road-network ETAs + hospital seed | Pre-computed matrix + JSON seed | None (self-hosted / Overpass) | Haversine × tortuosity (`1.32`/`1.58`) | **`₹0`** (infra inside cloud line) |

*\*`₹0.20` pilot / `₹0.18` bulk state SMS rate + `₹5,900` PE incl. GST (`60k SMS/dist/yr`). At `₹0.16` enterprise slab, state SMS drops to `₹3,45,740` (total state `₹50.02L/yr` vs `₹50.45L/yr`).*

---

## 2. Detailed Integration Playbooks

### 2.1 `DIGIPIN` (India Post / NRSC / IIT Hyderabad — Apache 2.0)
- **Official Spec & Repo:** `https://github.com/INDIAPOST-gov/digipin` (Python package `digipinpy`).
- **Sandbox Steps:** Zero registration. Install `digipinpy` or vendor the deterministic 4m×4m grid function directly into `digipin_codec.py`. Run unit test asserting **Dak Bhawan = `39J-49L-L8T4`**, **Lahunipara = `2M2-KC6-K2TM`**, **Rajamunda = `2M2-K39-JPPP`**.
- **Data Exchanged:** `(lat, lon) ↔ 10-char code` (unhyphenated `2M2KC6K2TM` in DB `CHAR(10)` and `CR` frame; hyphenated `2M2-KC6-K2TM` in UI/API/`eDAR`).
- **Failure Handling:** Coordinates outside the Indian bounding box return `null` `digipin` with raw `(lat, lon)` preserved.

### 2.2 Android ELS (`112` ERSS)
- **Docs:** India ERSS `112` (`https://112.gov.in`) + Google Android Emergency Location Service.
- **Sandbox Steps (v1 Pilot):** Requires formal request through **Odisha Commerce & Transport Dept / Home Dept** to connect the `112` PSAP CAD relay in read-only webhook mode. Not reachable publicly in the hackathon MVP.
- **Data Exchanged:** Device-fused GPS/Wi-Fi/cell uncertainty radius (`lat, lon, accuracy_m, timestamp`) sent via HTTPS/SMS directly to `112`.
- **Failure Handling:** When a bystander dials from a 2G feature phone or non-ELS device, falls back seamlessly to Exotel cell-sector lookup + Odia IVR landmark confirmation.

### 2.3 TRAI DLT Transactional SMS
- **Portal:** Any operator DLT portal — e.g. Jio TrueConnect (`https://trueconnect.jio.com`), Airtel DLT (`https://www.airtel.in/business/commercial-communication`), or Vilpower (`https://www.vilpower.in`).
- **Sandbox Steps (v1 Pilot):**
  1. Register **Principal Entity (PE)** under SHAS / Commerce & Transport Dept or pilot SPV (**`₹5,900`** incl. 18% GST).
  2. Register 6-char transactional Header (e.g., `ODRAHT` — Service Implicit).
  3. Pre-approve 5 ASCII GSM-7 templates matching `CR`, `RV-SMS`, `AK`, `SL`, and Odia Family Care-Location Card (`F-15` uses Unicode UCS-2 if sent in Odia script → verify 70-char segment pricing, or send bilingual short template!).
- **Auth:** PE ID + Template ID + aggregator API key; inbound webhooks signed with `X-Signature` (`HMAC-SHA256`).
- **Failure Handling:** Token bucket per sender HMAC (`12 req/min`) stops wallet drain (`R-08`); carrier DLR timeouts trigger 1 retry then fall back to 10s IVR confirm.
- **Cost Breakdown:** `1-dist = ₹5,900 + (60,000 × ₹0.20 × 1.18) = ₹20,060/yr`. `30-dist = ₹5,900 + (18,00,000 × ₹0.18 × 1.18) = ₹3,88,220/yr`.

### 2.4 Exotel (Missed-Call, Odia IVR & Inbound SMS)
- **Docs:** `https://developer.exotel.com/api/`
- **Sandbox Steps:** Sign up for trial virtual number (`ExoPhone`) → configure Passthru applet for missed-call trigger + 3-key Odia DTMF IVR (`1`=2W/head, `2`=bleed, `3`=unconscious) → point webhook URL to `POST /v2/sms/inbound`.
- **Auth:** HTTP Basic (`API_KEY:API_TOKEN`) + IP allowlist + `HMAC-SHA256` webhook verification.
- **Critical Security Rule (`R-11`):** Exotel passthru/worker strips raw 6-digit PIN **in memory** immediately after computing `SHA-256(K_srv || MSISDN || geo || ts || PIN_6)`; disable call-recording & SMS-body retention on the ExoPhone flow.
- **Cost Breakdown (incl. 18% GST):**
  - 1-dist pilot (`Believer` plan `₹19,999/11mo` annualized to 12mo incl. `10,364` credits): **`₹25,744/yr`**.
  - 30-dist state (`Influencer` plan `₹49,499/11mo` annualized net of `42,545` credits vs `90k` min): **`₹1,19,715/yr`**.

### 2.5 Bhashini Dhruva ASR (`M-02` — Optional Online-Only)
- **Portal:** `https://bhashini.gov.in` · API docs: `https://bhashini.gitbook.io/bhashini-apis`
- **Sandbox Steps:** Register on Bhashini portal → generate `userID` + `ulcaApiKey` → call pipeline config for `sourceLanguage: "or"` (`IndicConformer` ASR model).
- **Data Exchanged:** Short (`≤10s`, 16 kHz mono WAV) anonymous incident voice clip → Odia transcript → passed to rule-based `M-03` MIST normalizer. **No voice clip persisted beyond inference.**
- **Failure Handling (`R-06`):** Open Odia ASR shows `~15–45%` WER under highway/tipper noise. Hard timeout **`2.5s`**; any timeout, HTTP error, or low confidence silently falls back to the **4-tap icon UI (`<6s`)**.

### 2.6 ABDM / NRCeS `FHIR R4 (4.0.1)`
- **Docs:** `https://sandbox.abdm.gov.in` · Implementation Guide: `https://nrces.in/ndhm/fhir/r4/`
- **Sandbox Steps (v1 Pilot):** Register app in ABDM Sandbox (Milestone M1/M2) → receive `clientId`/`clientSecret` for `HFR` (Health Facility Registry) lookup and `ABHA` linking post-stabilisation. **MVP strictly exports locally validated JSON (`API-09`) with `Temp-UUID`.**
- **Data Exchanged (Minimized Mapping):**

| `RAHAT-SETU v2.1` | NRCeS `FHIR R4` | `eDAR` (MoRTH) | `TMS 2.0` (NHA) |
|---|---|---|---|
| `incident_id` | `Composition.identifier` | `Accident_ID` | `Treatment_ID` |
| `geo_point`, `digipin` | `Location.position` + `Encounter.period` | GPS Lat/Lon + DT | Accident Timestamp |
| `temp_victim_uuid` → ABHA | `Patient.identifier` (masked) | Victim / MLC No. | PM-RAHAT Beneficiary |
| `hospital_id` | `Organization.identifier` (HFR) | Hospital ID | GJAY Hosp Code |
| `triage_flags` (non-diag) | `Observation` (admin note) | MOI / Helmet | Life-Threat? |
| Arrival + Care | `Composition` (`DischargeSummaryRecord`) | MLC Link | Pre-Auth `≤₹1.5L` |
| `sla_due_at` | `Provenance` + `Task.status` | Police Auth `24/48h` | Days 2–7 release |
| `commit_hash` | **Excluded (`DPDP`)** | `Rah-Veer` Ref | N/A (PFMS) |

- **Failure Handling:** Zero blocking on admission — if ABDM/HFR is unreachable, `Temp-UUID` and hospital internal code keep admitting the victim (`ADR-0006`).

### 2.7 MoRTH `eDAR` / `iRAD` & NHA `TMS 2.0` / `PM-RAHAT`
- **Portals:** `eDAR` (`https://edars.nic.in`, NIC/MoRTH) · `TMS 2.0` / `PM-JAY` (`https://tms.pmjay.gov.in`, NHA) · Odisha `SHAS` (`https://bsky.odisha.gov.in`).
- **Sandbox Steps:** **No open public write sandbox exists.** v1 pilot requires MoU-backed API credentials from **Odisha Police Crime Branch (`eDAR` nodal)** and **SHAS Odisha (`PM-RAHAT` / `GJAY`)**. Until approved, `RAHAT-SETU` uses the **zero-API clipboard/JSON draft** bridge: PMAM copies pre-filled fields into `TMS 2.0` and SI opens the pre-filled `eDAR` row.
- **Data Reconciliation Note (`R-09`):** Before live Sundargarh pilot, reconcile the 2025 Assembly district reply (`622` crashes / `394` deaths) against live CDMO / `eDAR` records.

### 2.8 SHAS / CGRMS `14555` (Turn-Away & `CT:DOWN` Audit)
- **Role:** Receives immutable monthly/event summaries of `E-06` `turned_away=true` and `E-03` `DECLINE` reasons (`R-03`, `R-07`).
- **Failure Handling:** Always written locally to append-only `E-06` & `E-04` first; outbound grievance webhook retries with exponential backoff (never delays ambulance reroute).

### 2.9 OSRM `5.x` & OSM Overpass API
- **Endpoints:** Overpass (`https://overpass-api.de/api/interpreter`, cached offline) + self-hosted `osrm-backend` (`https://project-osrm.org/`) loaded with Geofabrik eastern-zone India extract.
- **MVP Seed:** 15–25 Sundargarh/Khordha hospitals pulled via Overpass + public SHAS/PM-JAY list; live beds, CT status, and queue minutes flagged **`is_simulated_seed: true` (`R-09`)**.
- **Failure Handling:** `500 ms` circuit-breaker timeout on OSRM triggers fallback to pre-computed road matrix or Haversine × tortuosity (`1.32×` plains / `1.58×` ghat), adjusted by `speed_mult` (`-20%` / `-40%` monsoon sweep).
