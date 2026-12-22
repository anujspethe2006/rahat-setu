# PRD — Product Requirements Document (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Product & Backend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PERSONAS](PERSONAS.md) · [USER_JOURNEYS](USER_JOURNEYS.md) · [USER_STORIES](USER_STORIES.md) · [FEATURES](FEATURES.md) · [METRICS](METRICS.md) · [ARCHITECTURE](../03-engineering/ARCHITECTURE.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Background & Problem Statement

India's post-crash care gap turns survivable highway crashes into fatalities. According to MoRTH's *Road Accidents in India 2025* (released mid-December 2026), India recorded **5,03,945 accidents** (+3.3% YoY), **1,84,769 deaths** (+4.3% vs 1,77,175 in 2024), and **4,94,321 injuries**, raising national crash severity to **36.7 deaths per 100 accidents** (up from 36.3 in 2024 and 21.6 in 2005). Rural roads account for **71.5%** of deaths (1,32,085), while National and State Highways represent **5.1%** of the road network yet carry **58.4%** of deaths. Two-wheeler (2W) riders represent **47.7%** (88,070; 59,161 unhelmeted) and pedestrians **20.4%** (37,681).

Odisha is far deadlier than the national baseline: in 2025 it recorded **12,782 accidents**, **6,483 deaths** (+5.6% vs 6,142 in 2024), and **10,806 injuries** — a severity of **50.7 deaths per 100 accidents** (**+38.1% deadlier** than India 2025). Two-wheeler riders comprise **48.1%** (3,119 deaths; 1,848 unhelmeted, +9%). In Sundargarh (MoRTH top-100 district #84; NH-143/SH-10 mining corridor), transport/police records show **902 accidents / 521 deaths / 701 injuries** in 2024 and **1,515 cumulative deaths across 2023–2025** *(caveat: reconcile 2025 Odisha Assembly district reply `622 crashes / 394 deaths` with CDMO/`eDAR` before live pilot)*. In Khordha (NH-16 urban/peri-urban corridor), 2025 saw **954 crashes / 276 deaths** (Jan–Aug 2026: 910 / 265).

### The Systemic Failure Mode (Why Policy Alone Did Not Close the Gap)
India and Odisha **already passed** the financing, legal, and staffing mandates:
1. **`PM-RAHAT` (13 Feb 2026, MV Act s.162; S.O. 2015(E), 2489(E), 952(E)):** Up to **₹1.5 lakh cashless care for 7 days** across all road categories, requiring mandatory police `eDAR` authentication within **24h (non-life-threatening)** or **48h (life-threatening)**. Facial/biometric admission norms were subsequently relaxed/exempted after district authorities flagged severe delays for unconscious/disfigured crash victims.
2. **Odisha `108` Ambulance SOP (10 Dec 2026):** Authorized **866 core `108` ambulances** (428 replaced for ₹111 Cr = ₹25.93L/vehicle; wider EMAS Ph-II ₹2,398.45 Cr/5 yr = ₹479.69 Cr/yr) to drop **RTA victims strictly** at **~789–790 GJAY/AB-PMJAY private hospitals** — **and explicitly prohibited `108` ambulances from executing secondary transfers** of stabilized patients from an empanelled hospital to a higher center.
3. **`Rah-Veer` Good Samaritan Scheme (21 Apr 2025):** Raised reward from ₹5,000 to **₹25,000** (max 5×/year), but requires police verification + District Evaluation Committee (DEC) + Aadhaar/PFMS — creating direct tension with **MV Act s.134A** anonymity at the crash scene.
4. **Existing Frontline Assets:** 24×7 `Arogya Mitra` (PMAM) help desks mandated at every GJAY/AB-PMJAY hospital, `Project Rakshak` (30,000-volunteer target), and Odisha Police `Bipad Bandhu` (₹2,000/certified helper).

Yet a PubMed-indexed Indian trauma study (Puducherry tertiary centre, *J Educ Health Promot*) documented **67.7% (`n = 424`)** of RTA victims arriving as **inter-hospital referrals**, not direct from the scene — driving mean time-to-facility far beyond the Golden Hour. **RAHAT-SETU v2.1** supplies the missing low-bandwidth logistics wire connecting a stranger's 2G phone → a live CT-ready hospital (avoiding Odisha's Dec 2026 `108` transfer trap) → zero-biometric `Arogya Mitra` ACK → pre-filled `FHIR R4`/`eDAR`/`TMS 2.0` draft → `24h/48h` police SLA countdown → anti-hijack `Rah-Veer` claim receipt.

---

## 2. Goals & Non-Goals

### Goals
- **G-01 (Primary — Transfer-Trap Elimination):** Reduce simulated inter-hospital secondary-transfer traps (`ETDC` penalty events caused by routing critical trauma to CT-less clinics) by routing `(U1 | B1 | M2+H0)` cases only to capability-gated, ACK-confirmed hospitals.
- **G-02 (Zero-Cold-Start Citizen Trigger):** Enable any 2G keypad phone bystander (`P-01`) to trigger an emergency alert with `DIGIPIN` area pin and `Rah-Veer` commitment in **<45 seconds** without installing an app, possessing 4G data, or disclosing Aadhaar at the scene.
- **G-03 (Zero New Hospital Headcount):** Route all pre-arrival ACK and `TMS 2.0` draft prep to the **existing 24×7 `Arogya Mitra` (PMAM)** desk (`P-04`) — zero additional clicks for ER nurses or physicians (`P-05`).
- **G-04 (`PM-RAHAT` Cashless Continuity):** Protect victims (`P-02`) from biometric gate rejection via `Temp-UUID → ABHA` arrival records and protect hospitals from unpaid claims via live `24h/48h eDAR` SLA countdowns + `T-6h` SMS nudges to Police SIs (`P-06`).
- **G-05 (Anti-Hijack Good Samaritan Integrity):** Eliminate bearer-receipt theft of the ₹25,000 `Rah-Veer` payout using peppered `SHA-256` Commit-Reveal + `msisdn_hmac` `5/yr` velocity cap + 3-party corroboration quorum.
- **G-06 (Regulatory Cleanliness):** Remain **100% outside `CDSCO/MD/GD/MDSW/01/2026`** medical-device licensing by keeping all logic strictly non-diagnostic emergency logistics.

### Non-Goals (Out of Scope by Design)
- **NO** clinical diagnosis, TBI/hemorrhage severity scoring, or autonomous medical triage (`CDSCO/MD/GD/MDSW/01/2026` non-MDSW boundary).
- **NO** general navigation, parking, or urban traffic-flow signal optimization (explicitly disqualified by Unstop/CoERS).
- **NO** mandatory smartphone app installation for bystanders, nor mandatory facial/biometric gate authentication for crash victims.
- **NO** live unapproved writes to production NIC `eDAR`, NHA `TMS 2.0`, EMRI/ZHL `108` CAD, or PFMS APIs in the hackathon MVP (schema-validated mock adapters only).
- **NO** roadside IoT hardware in MVP (`BIPAD-MESH` 865 MHz LoRa milepost is strictly `v2` roadmap).

---

## 3. Success Metrics Summary

Full taxonomy in [METRICS.md](METRICS.md).

| Metric | Phase | Target | Measurement Basis |
|---|---|---|---|
| **North Star:** Median time-to-definitive-care delta (`ΔT_def`) vs Blind Nearest | MVP (sim) / v1 (pilot) | **≥20 min saved** across `N=1,000` mixed crashes (NH-143 scenario: `-65 min` illustrative) | `F-12` Monte Carlo (`E-10`) / live `108` timestamps |
| Secondary-transfer trap rate (`CHC/no-CT` drops for critical flags) | MVP (sim) / v1 (pilot) | **<5%** at 0% stale; **<15%** at 20% stale | `E-03.skip_reason`, `E-06.ct_worked` |
| `Arogya Mitra` 1-tap ACK rate within `90s` web / `180s` SMS | MVP / v1 | **≥90%** (demo 100%) | `E-03.acked_at - offered_at` |
| `eDAR` police authentication completed before `24h/48h` SLA | v1 (pilot) | **≥85%** on-time (target ≥92% by Day 90) | `E-07.authenticated_at ≤ E-01.sla_due_at` |
| Commit-Reveal tamper/replay rejection rate | MVP (test suite) | **100%** (0 false accepts across attack suite) | Automated `pytest` crypto suite (`F-04`) |
| 4-icon PWA cold-load bundle size (gzipped) | MVP / v1 | **<50 KB** | Vite build report (`F-03`) |
| Offline-to-trigger completion time (4-icon fallback) | MVP / v1 | **<6 seconds** | Playwright E2E + field drill (`F-03`, `F-13`) |
| Cost per district per year (bottom-up incl. 18% GST) | v1 (pilot / state) | **≤₹3.56L** (1-dist) / **≤₹1.68L** (30-dist) | Verified unit economics (`COST.md`) |

*(Note: All MVP time deltas are framed honestly as **time-to-definitive-care logistics proxies**, never claimed as clinical mortality reductions.)*

---

## 4. Personas Summary

Full profiles in [PERSONAS.md](PERSONAS.md):
- **P-01 — Ramesh (46):** NH-143 dhaba owner, 2G keypad phone, low literacy, Odia speaker; fears police summons (`MV Act s.134A`).
- **P-02 — Bikash (24) & Family:** Unconscious 2W rider & mother; needs zero-deposit cashless `PM-RAHAT` (`₹1.5L/7d`) and exact hospital SMS clarity.
- **P-03 — Prakash (29):** `108` EMRI paramedic, Bonai/Lahunipara; needs one-line unambiguous CT-ready destination avoiding the Dec 10 transfer ban.
- **P-04 — Sunita (31):** 24×7 `Arogya Mitra` (PMAM) desk clerk, JP Hospital Rourkela; existing paid role; 1-tap ACK + pre-filled `TMS 2.0` draft.
- **P-05 — Dr. Nayak (39):** ER trauma physician; needs non-diagnostic pre-arrival flags (`M2, H0, B1, U1`) 20–60 min early; zero new data-entry burden.
- **P-06 — SI Biswal (44):** Lahunipara PS `eDAR` officer; needs pre-filled packet + `T-6h` SMS nudge to authenticate within 2 min before `24h/48h` lapses.

---

## 5. Scope Boundary: MVP (Hackathon) vs v1 (Production Pilot) vs v2

| Dimension | MVP (Hackathon — 95.5h, freeze H72) | v1 (90-Day Pilot — Sundargarh & Khordha) | v2 (6–12 Months — 30 Districts / Scale) |
|---|---|---|---|
| **Geography** | Seeded Sundargarh (NH-143) + Khordha (NH-16) corridor JSON | 15–25 verified hospitals + 25 PS in Sundargarh, then Khordha | All 30 Odisha districts (~789–790 GJAY + public hubs) |
| **2G Ingress (`F-01`)** | Real GSM-7 codec + local webhook simulator | Exotel DLT + `112` ERSS SIP/PRI trunk | State-wide `112`/`108` CAD embedded trunk |
| **Hospital Data (`F-05`/`F-06`)** | `SIMULATED_SEED` beds/CT clearly labelled on UI/API | Live 4h PMAM heartbeat + voice confirm fallback | Automated HL7/HIS bed-feed integration |
| **Routing (`F-05`)** | Real deterministic `ETDC` + Haversine/OSRM matrix | Live OSRM + monsoon/roadblock speed multipliers | Dynamic traffic + `NAADI-108` pre-positioning (`F-16`) |
| **Health & Police Rails (`F-07`/`F-08`/`F-09`)** | Schema-validated `FHIR R4` + `eDAR` + `TMS 2.0` JSON export; simulated SI SSO | Authorized sandbox/prod write APIs with NIC `eDAR`, NHA `TMS 2.0`, ABDM HFR/ABHA | Live PFMS/DigiLocker `Rah-Veer` payout webhook |
| **Volunteer & Dead-Zone (`F-17`/`F-18`)** | Documented integration seams only (Won't) | Pilot SOP alignment with `Project Rakshak` | `Bipad Bandhu` alert ring + `BIPAD-MESH` 865 MHz LoRa |
| **Database & Hosting** | SQLite `3.46+`, local offline demo | PostgreSQL `16` + PostGIS `3.7.0`, AWS `ap-south-1` (Mumbai) | Multi-AZ HA PG/PostGIS or NIC MeghRaj + WORM S3 |

---

## 6. Functional Requirements (Per Feature `F-01`..`F-18`)

All IDs match [PROJECT_BRIEF.md](../00-overview/PROJECT_BRIEF.md). User stories are detailed in [USER_STORIES.md](USER_STORIES.md).

### `F-01` — 2G Missed-Call / Odia IVR / ASCII `<160B` SMS Ingress (`RS2`) · *Must*
- **Description:** Accepts emergency triggers from non-smartphone 2G handsets via missed call → 3-key Odia IVR callback, or direct GSM-7 ASCII SMS (`2G-TXT`, **38 B**), producing canonical `CR` frame (**80 B**). Gateway strips raw 6-digit PIN in memory immediately after computing peppered `SHA-256` (`R-11`).
- **User Stories:** `US-01`, `US-02`, `US-03`
- **Acceptance Criteria:**
  - `POST /v2/sms/inbound` (`API-02`) parses `2G-TXT` (38 B), `RV-SMS` (32 B), and `AK` (65 B) strictly within GSM-7 ASCII `<160 B` (`E-08`).
  - Raw 6-digit PIN never appears in `E-01`, `E-04`, `E-08`, or application logs.
  - Duplicate triggers within `(±500m, ±15 min)` deduplicate into a single `incident_id` while attaching corroborating caller records.
- **MVP vs v1:** MVP = real codec + local webhook simulator · v1 = Exotel DLT + `112` trunk.

### `F-02` — `DIGIPIN` 4m×4m Encoder/Decoder · *Must*
- **Description:** Pure Python/TS implementation of India Post + IIT-H + ISRO NRSC `DIGIPIN` (Apache 2.0, `digipinpy` spec v1) encoding `(lat, lon)` to a 10-char grid code (canonical `2M2KC6K2TM` in `CR` wire frame; formatted `2M2-KC6-K2TM` for human display).
- **User Stories:** `US-02`, `US-08`, `US-16`
- **Acceptance Criteria:**
  - Passes official Dak Bhawan vector `39J-49L-L8T4` bit-for-bit plus NH-143 vectors Lahunipara (`2M2-KC6-K2TM`) and Rajamunda (`2M2-K39-JPPP`).
  - Rejects coordinates outside India's `DIGIPIN` bounding box with `422 Unprocessable Entity`.
- **MVP vs v1:** MVP = real local library · v1 = same + `Android ELS` (`112` fused `<50m` GPS).

### `F-03` — Pre-Cached `<50 KB` 4-Icon Field PWA · *Must*
- **Description:** Ultra-light offline-first PWA designed strictly for **repeat responders** (`Project Rakshak` volunteers, dhaba owners via QR, `108` EMTs — avoiding the cold-start fallacy for first-time bystanders). Stores crash trigger locally via Service Worker/IndexedDB and launches native `sms:` intent when data fails.
- **User Stories:** `US-04`, `US-05`
- **Acceptance Criteria:**
  - Total gzipped JS+CSS+SVG bundle **<50 KB**; interactive in **<1.5s** on simulated slow 3G/offline cache.
  - 4 large tappable icons (`≥56×56 px`): `2W/Crash (M2)`, `No Helmet (H0)`, `Heavy Bleed (B1)`, `Unresponsive (U1)`. Completes trigger in **<6 seconds**.
  - Falls back to pre-populated `sms:` URI (`38 B` `2G-TXT` frame) when offline.
- **MVP vs v1:** MVP = working local PWA · v1 = distributed via QR stickers at 200 NH-143/NH-16 dhabas & toll plazas.

### `F-04` — Dual-Mode `SHA-256` Commit-Reveal `Rah-Veer` Receipt + `5/yr` Cap · *Must*
- **Description:** Replaces hijackable bearer tokens with cryptographic commitment: **Mode A (2G/IVR):** `H = SHA-256(K_srv || MSISDN || geo || ts || PIN_6)` (server pepper prevents offline brute force); **Mode B (App):** `H = SHA-256(MSISDN || geo || ts || salt_64b)`. Pre-arrival frames transmit only `H[0:24]` (`24` hex chars). Reveal is single-use, atomic, and enforces `msisdn_hmac` `≤5` claims/calendar year (`E-05`).
- **User Stories:** `US-06`, `US-07`, `US-18`
- **Acceptance Criteria:**
  - `API-01` enforces `UNIQUE(commit_hash)`; replay returns `409 Conflict`.
  - `API-06` executes atomic `COMMITTED → REVEALED` transition; `reveal_tries ≥ 5` transitions state to `LOCKED` (`423 Locked`).
  - Copied `H[0:24]` or wrong PIN fails reveal deterministically and logs an immutable `E-04` audit event.
  - 6th `Rah-Veer` claim in a year for the same `msisdn_hmac` flags `CAP_EXCEEDED` for DEC review (never silently deleted).
- **MVP vs v1:** MVP = real crypto + tamper test suite · v1 = Odisha state portal + DigiLocker/PFMS payout webhook.

### `F-05` — Capability-Gated `ETDC` Trauma Router + Dec 2026 Transfer-Ban Guardrail · *Must*
- **Description:** Deterministic non-ML scorer (`M-01`): `ETDC(h) = T_drive + T_queue + T_2nd_xfer + T_admin`. For critical flags `(U1 | B1 | M2+H0)`, facilities missing `has_ct_24x7` OR `trauma_team` incur `T_2nd_xfer = 45m private ambulance wait + T_drive(h → tertiary)` — encoding Odisha's **10 Dec 2026 `108` secondary-transfer ban**. Un-ACKed facilities incur `T_admin` (default `18m`). Freshness decay penalizes hospitals whose `last_pulse_at > 4h` (`R-01`).
- **User Stories:** `US-08`, `US-09`, `US-10`
- **Acceptance Criteria:**
  - `API-03` returns ranked list with explicit `skip_reason` (e.g., `NO_CT_108_TRANSFER_TRAP`, `PULSE_STALE_4H`) stored in `E-03`.
  - On seeded Lahunipara NH-143 scenario (`M2, H0, B1, U1`), CHC Lahunipara (`146m`) is rejected, RGH/Hi-Tech (`126m`) is backup #2, and JP Hospital (`81m`) wins (`-65m / -45m`).
  - Sensitivity toggle displays `-25m` (RGH queue `18m`) and `-7m` (RGH queue `0m`, un-ACKed `18m`).
- **MVP vs v1:** MVP = deterministic algorithm on Sundargarh/Khordha seed · v1 = live OSRM + traffic/monsoon speed feed.

### `F-06` — `Arogya Mitra` (PMAM) 1-Tap ACK (`90s` web / `180s` SMS) + 4h TTL Heartbeat · *Must*
- **Description:** Routes dispatch offer cards to the **existing 24×7 `Arogya Mitra` desk** (`P-04`). Clerk taps `ACCEPT` or `DECLINE` (with mandatory reason code: `CT_DOWN`, `NO_ICU`, `NO_SURGEON`, `DIVERT`) and submits 1-tap shift heartbeat (`API-05`) updating `ct_queue_min`, `icu_free`, `has_ct_24x7` (`E-02`). Un-ACKed offers auto-cascade to backup #2 after `90s` (web) or `180s` (SMS `AK` frame, 65 B).
- **User Stories:** `US-11`, `US-12`
- **Acceptance Criteria:**
  - `API-04` transitions `E-03.status` atomically (`OFFERED → ACCEPTED | DECLINED | EXPIRED`).
  - Missed heartbeat `>4h` reduces hospital freshness score and displays explicit `STALE` amber badge.
  - Every `DECLINE` logs actor, timestamp, and reason code in `E-04` for monthly NHM GJAY audit (`R-03`).
- **MVP vs v1:** MVP = Working Desk UI + TTL timer · v1 = live SMS/WhatsApp + 10s IVR confirm fallback.

### `F-07` — Zero-Biometric Arrival + `Temp-UUID → ABHA` Admission Record · *Must*
- **Description:** Honors the `PM-RAHAT` biometric/facial rollback so unconscious or facial-trauma victims receive immediate cashless stabilization. Generates `Temp-UUID` linked to `incident_id` (`E-01`), optionally reconciled to `ABHA` later when identity/family is available — zero blocking gate check.
- **User Stories:** `US-13`, `US-14`
- **Acceptance Criteria:**
  - Arrival admission succeeds with zero Aadhaar, zero biometric/face token, and zero deposit field required.
  - Record cleanly displays `PM-RAHAT: ACTIVE (₹1.5L / 7d)` and `BIOMETRIC_GATE: EXEMPT`.
- **MVP vs v1:** MVP = DB + API + UI badge · v1 = ABDM HFR/ABHA sandbox/production reconciliation.

### `F-08` — Pre-Filled `FHIR R4` + `eDAR` + `TMS 2.0` Draft Export · *Must*
- **Description:** Generates a single NRCeS-aligned **`FHIR R4` (`4.0.1`) Bundle** (`API-09`) mapped simultaneously to `eDAR` (`Accident_ID`, `DIGIPIN`, MOI/Helmet, `Police Auth 24/48h`) and `TMS 2.0` (`Treatment_ID`, GJAY Hosp Code, `Life-Threat?`, `Pre-Auth ≤₹1.5L`). Excludes helper `commit_hash`/`msisdn_hmac` from clinical FHIR payload for `DPDP` data minimization!
- **User Stories:** `US-14`, `US-16`
- **Acceptance Criteria:**
  - `GET /v2/fhir/{id}/bundle` returns schema-valid JSON with `Composition`, `Location`, `Encounter`, `Organization`, `Observation` (admin flags), `Provenance`, `Task`.
  - Automated test verifies helper phone/PIN/`commit_hash` are **absent** from the FHIR bundle.
- **MVP vs v1:** MVP = validated JSON export + copy/download · v1 = authorized NIC/NHA API write integration.

### `F-09` — Live `24h/48h eDAR` Police-Auth SLA Countdown + `T-6h` SMS Nudge · *Must*
- **Description:** Starts `sla_due_at = created_at + 48h` (`RED` / life-threatening flag `U1 | B1`) or `+24h` (`AMBER` / non-life-threatening) on arrival/reveal (`E-07`). Issues automated `SL` SMS frame (**62 B**) at `T-6h` before expiry to prevent `PM-RAHAT` Days 2–7 claim denial.
- **User Stories:** `US-16`, `US-17`
- **Acceptance Criteria:**
  - SI Dashboard visibly separates `RED (<6h remaining)` / `AMBER` / `AUTHENTICATED` rows with ticking HH:MM:SS timer.
  - `API-08` (`POST /v2/edar/{id}/authenticate`) transitions `edar_status` to `AUTHENTICATED`, stops SLA clock, unlocks Days 2–7 flag, and advances `E-05` to DEC queue.
- **MVP vs v1:** MVP = live SI Dashboard + simulated `SL` frame preview · v1 = Odisha Police SSO + DLT SMS.

### `F-10` — 2-Second Paramedic Drop-Off Check + `CT:DOWN` Audit Log · *Should*
- **Description:** Single modal triggered on ambulance drop-off capturing two booleans (`CT Worked?`, `Victim Turned Away?`) plus optional code (`E-06`). Flags discrepancies between hospital self-reported `CT:Y` and reality; turn-away triggers instant reroute offer + SHAS/CGRMS `14555` audit log entry (`R-07`).
- **User Stories:** `US-15`
- **Acceptance Criteria:**
  - Submits via `API-07` in ≤2 taps; creates `E-06` and updates `E-02.trust_score` delta.
  - `turned_away = true` automatically surfaces next-ranked hospital offer and flags `GRIEVANCE_14555_DRAFT`.
- **MVP vs v1:** MVP = working modal + decline log · v1 = automated SHAS/CGRMS `14555` ticket dispatch.

### `F-11` — Split-Screen Dispatch Race (`Blind Nearest` vs `RAHAT-SETU`) · *Must*
- **Description:** Interactive synchronized MapLibre GL comparison showing simultaneous NH-143 dispatch outcomes: left pane routes blindly to nearest clinic (`CHC Lahunipara`, secondary-transfer bounce = `146m`); right pane executes `ETDC` gated routing (`JP Hospital Rourkela`, `81m`, `-65m` delta).
- **User Stories:** `US-19`
- **Acceptance Criteria:**
  - Runs 100% offline using bundled Sundargarh/Khordha corridor GeoJSON and precomputed route polylines.
  - Displays live dual stopwatch, `SKIP` badge on CHC Lahunipara, and sensitivity slider (`RGH queue: 0m / 18m / 38m`).
- **MVP vs v1:** MVP = live interactive demo race · v1 = historical incident playback analytics.

### `F-12` — `N=1,000` Discrete-Event Monte Carlo & Rule 02 Failure Sweeps · *Must*
- **Description:** Reproducible CLI benchmark (`sim_benchmark.py`, fixed seed stored in `E-10`) simulating 1,000 synthetic rural/highway crashes across stale hospital pulse rates (`0%`, `20%`, `40%`) and monsoon/coal-truck speed multipliers (`1.0×`, `0.8×`, `0.6×`).
- **User Stories:** `US-20`
- **Acceptance Criteria:**
  - Outputs deterministic JSON summary + PNG charts (distribution of minutes saved, trap rate %, 95% CIs) reproducible from a fresh clone with one command.
  - Every chart carries explicit label `SIMULATED CORRIDOR MODEL — LOGISTICS TIME PROXY`.
- **MVP vs v1:** MVP = real CLI + charts + JSON · v1 = quarterly NHM/CoERS audit generator.

### `F-13` — Optional Bhashini Odia ASR Adapter + 4-Tap Icon Fallback · *Could*
- **Description:** Online-only integration with Bhashini Dhruva API (`IndicConformer`, `sourceLanguage: "or"`, `M-02`) paired with non-diagnostic rule-based MIST tag normalizer (`M-03`). Because Odia ASR degrades under highway/monsoon noise (`~15–45%` WER), the 4-tap icon flow (`F-03`) is mandatory fallback.
- **User Stories:** `US-05`, `US-21`
- **Acceptance Criteria:**
  - Adapter timeout (`>3s`), offline state, or low-confidence output immediately switches to 4-tap icons without losing GPS/`DIGIPIN`.
  - Test bench reports WER across clean vs synthetic highway noise fixtures (`Rule 02` honesty).
- **MVP vs v1:** MVP = adapter + WER test bench (first cut if behind H72) · v1 = production Dhruva WSS/REST.

### `F-14` — Tamper-Evident Hash-Chained Audit Timeline (`CERT-In` 180d) · *Must*
- **Description:** Append-only ledger (`E-04`) linking every incident event via `prev_hash = SHA-256(previous row)` with `API-10` verification endpoint.
- **User Stories:** `US-22`
- **Acceptance Criteria:**
  - `GET /v2/audit/{id}/timeline` recomputes chain hashes and returns `chain_valid: true | false` + offending `seq_id`.
  - Mutating any historic SQL row causes verifier test to fail immediately.
- **MVP vs v1:** MVP = SQLite/PG chain + verifier UI · v1 = AWS S3 Object Lock WORM (`ap-south-1`, 180d `CERT-In`).

### `F-15` — Family Odia SMS Care-Location Card · *Should*
- **Description:** Sends Odia/English transactional SMS naming the exact destination hospital, `DIGIPIN`, `PM-RAHAT` cashless helpline (`14555` / `104`), and case ref — stopping panicked relatives from hospital-hopping.
- **User Stories:** `US-23`
- **Acceptance Criteria:**
  - Generates localized preview card (Odia + English + Hindi) with zero clinical diagnosis text and clear hospital landmark.
- **MVP vs v1:** MVP = simulated SMS preview card · v1 = TRAI DLT transactional header.

### `F-16` — `NAADI-108` Pre-Positioning Hotspot Overlay · *Could (v2)*
- **Description:** Roadmapped black-spot / mining-shift staging overlay for `108` ambulance base repositioning (absorbed concept from Council #2 `NAADI-108`, `8.18/10`).
- **User Stories:** `US-24` (Phase-2 backlog)
- **MVP vs v1:** Roadmapped (`v2`), cut first in hackathon schedule (`R-12`).

### `F-17` — `Bipad Bandhu` + `Project Rakshak` Volunteer Alert Ring · *Won't (MVP)*
- **Description:** Documented SMS radius-alert seam to Odisha's 30k `Rakshak` volunteers and Southern Range `Bipad Bandhu` responders. Out of scope for MVP.

### `F-18` — `BIPAD-MESH` 865 MHz LoRa Dead-Zone Milepost · *Won't (MVP)*
- **Description:** Documented hardware roadmap for zero-bar ghat/forest corridors (Koraput, Koida). Zero custom hardware in MVP.

---

## 7. Non-Functional Requirements (NFRs)

| Category | Target (MVP / v1) | Verification |
|---|---|---|
| **Performance** | `API-03` `ETDC` p95 **<150 ms** (MVP local) / **<250 ms** (v1 PostGIS); `API-01` p95 **<200 ms**; `F-03` PWA **<50 KB** gzipped | pytest-benchmark / k6 (`PERFORMANCE.md`) |
| **Availability** | MVP: local zero-internet reproducibility (`Rule 03`); v1: **99.9%** API uptime (`≤8.76h/yr` downtime) | Health check `API-12` + Multi-AZ RDS (`INFRASTRUCTURE.md`) |
| **Offline / Low-Bandwidth** | All emergency trigger wire frames **<160 B** GSM-7 ASCII; PWA works offline via Service Worker + `sms:` fallback; Race Demo works offline with bundled GeoJSON | Byte-count tests + DevTools offline mode |
| **Languages** | Odia (`or`, P0), Hindi (`hi`, P1), English (`en`, P1); Indic script rendering via `Nirmala UI` / `Noto Sans Oriya` | Visual QA + [LOCALIZATION.md](../02-design/LOCALIZATION.md) |
| **Accessibility** | **WCAG 2.2 AA** (exceeding **GIGW 3.0**'s WCAG 2.1 AA baseline); RPwD Act 2016 alignment; 48×48–56×56 px touch targets; glare-safe contrast | axe-core + manual screen reader (`ACCESSIBILITY.md`) |
| **Security** | Server-peppered `SHA-256` Commit-Reveal; TLS 1.3; mTLS for SMS gateway (`API-01`); RBAC JWT/SSO for PMAM/SI/EMT; rate limiting on `API-02`; 180d hash-chained audit logs (`CERT-In`) | Threat model & OWASP audit (`SECURITY_ARCHITECTURE.md`) |
| **Privacy (`DPDP 2023/2025`)** | Emergency basis **`s.7(f)`** (no blocking consent wall); `DPDP` Phase-3 Fiduciary rules targeted ahead of **13 May 2027**; raw PIN stripped at gateway; MSISDN stored solely as `msisdn_hmac`; helper PII omitted from `FHIR R4` bundle; **India data residency** (`ap-south-1` / MeghRaj) | Data inventory & DPIA (`PRIVACY.md`) |
| **Regulatory (`CDSCO`)** | `API-12` returns `mdsw_boundary: "logistics_only"`; UI/copy audit enforces zero diagnostic/triage claims | Copy lint + `MEDICAL_DEVICE.md` |

---

## 8. Assumptions, Dependencies & Open Questions

### Key Assumptions
1. Odisha's `108` ambulance SOP (10 Dec 2026) permitting drop-off at ~789–790 GJAY/AB-PMJAY private hospitals while prohibiting secondary transfers of stable patients remains in effect during 2027 pilots.
2. Existing 24×7 `Arogya Mitra` (PMAM) help desks have either a basic internet browser/tablet or a mobile phone capable of receiving/sending GSM-7 SMS (`AK` frame).
3. Cell-sector triangulation from telecom/Exotel trunk (or `Android ELS` on smartphones) provides area-level coordinates sufficient for dispatch triage (`100m–2km` rural fallback confirmed via Odia IVR landmark).

### External Dependencies
- **Hackathon MVP:** None required at runtime (all external rails mocked cleanly with schema validation). Build-time dependencies: `digipinpy` spec, OSM Overpass road/hospital export, public SHAS/PM-JAY list.
- **v1 Pilot:** TRAI DLT Principal Entity registration (`₹5,900` incl. GST), Exotel/telephony account (`₹25,744/yr` pilot), Commerce & Transport Dept / NHM / SHAS Odisha MoU, Odisha Police `eDAR` sandbox credentials, NHA `TMS 2.0` / ABDM HFR API onboarding.

### Open Questions (Every Item Has Owner & Target Date)
| ID | Open Question | Owner | Due Date | Resolution Path |
|---|---|---|---|---|
| **OQ-01** | Reconcile Sundargarh 2025 district counts (2024: `902/521`; 2025 Assembly reply: `622/394`; 2023–25 cum.: `1,515` deaths) | Suraj Saggam | **2026-12-25** (footnote) / **2027-01-20** (live CDMO) | Cross-check `eDAR`/CDMO scope (police FIR vs hospital records) and cite reconciled figure in v1 pilot charter. |
| **OQ-02** | Confirm exact Sundargarh `108` operator handoff contract (Ziqitza vs EMRI GHS) for CAD webhook integration | Rishabh Shah | **2027-02-05** | Verify during NHM/SHAS Odisha discovery meeting post-9 Jan 2027 felicitation. |
| **OQ-03** | Legal sign-off on gateway in-memory PIN stripping for `TRAI` telecom retention compliance (`R-11`) | Rishabh Shah | **2027-02-15** | Review with Exotel/DPO counsel prior to live DLT production traffic. |
| **OQ-04** | Minimum `CT:DOWN` decline threshold triggering automatic SHAS/GJAY audit escalation (`R-03`) | Anuj Pethe | **2027-02-20** | Co-design SLA policy with SHAS Odisha & District Collectorate (propose ≥3 unexplained declines/30d). |

---

## 9. Release Criteria

### MVP Release Gate (Hackathon Freeze — H72, 26 Dec 2026 00:30 IST)
- [ ] All 12 `Must` features (`F-01`..`F-09`, `F-11`, `F-12`, `F-14`) pass automated `pytest` + `Vitest` + `Playwright` checks.
- [ ] Exact GSM-7 frame byte counts verified: `CR=80B`, `2G-TXT=38B`, `RV-SMS=32B`, `AK=65B`, `SL=62B`.
- [ ] `DIGIPIN` matches Dak Bhawan (`39J-49L-L8T4`), Lahunipara (`2M2-KC6-K2TM`), Rajamunda (`2M2-K39-JPPP`).
- [ ] Fresh-clone offline run works via 1 command with zero internet dependency (`Rule 03`).
- [ ] `SIMULATED_SEED` badge visibly renders on all seeded hospital bed/CT records (`Rule 02`).
- [ ] Zero diagnostic language across UI, API, and docs (`CDSCO` boundary check).

### v1 Pilot Release Gate (90-Day Sundargarh Pilot — Q1–Q2 2027)
- [ ] DLT Principal Entity + transactional SMS headers live and rate-limited (`R-08`).
- [ ] Security pen-test + CERT-In 180-day WORM log retention active in AWS `ap-south-1`.
- [ ] 15–25 Sundargarh hospitals verified via physical CDMO audit (no `SIMULATED_SEED` left in prod).
- [ ] 100% of pilot `Arogya Mitra` desks and Lahunipara/Bonai/Rourkela PS SIs trained on 1-page Odia SOP cards.
- [ ] Formal DPIA completed ahead of `DPDP Rules 2025` Phase 3 effective date (**13 May 2027**).
