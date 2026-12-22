# PROJECT_BRIEF — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: **Baseline v1.0 (Single Source of Truth)** · Last updated: **2026-12-23**  
> Related: [PRD](../01-product/PRD.md) · [ARCHITECTURE](../03-engineering/ARCHITECTURE.md) · [HACKATHON_PLAN](HACKATHON_PLAN.md) · [MAP](../../MAP.md)

---

## 1. Identity & One-Liner
- **Product Name:** **RAHAT-SETU** *(v2.1 — upgraded post-council with `TAEI`/`iRAD`/`TARA` positioning & `PM-RAHAT` biometric-rollback design)*
- **Meaning:** *Bridge to Relief* — connecting bystander → `108` ambulance → ready trauma hospital → police `eDAR` → `PM-RAHAT` cashless care & `Rah-Veer` reward.
- **One-Liner:** *No hospital door stays closed in the Golden Hour — capability-gated trauma routing, zero-app 2G emergency trigger, `PM-RAHAT` 24h/48h police SLA bridge, and anti-hijack commit-reveal `Rah-Veer` receipts.*
- **Theme (Official):** **Theme 03 — Emergency Care That Saves Crash Victims**
- **Idea Type:** `Exists-weak → leapfrog` (evolves beyond `TAEI` hospital registries, `108` static CAD, and `GoodSAM`-style volunteer apps with Odisha's Dec 2026 `108` transfer-ban guardrail, 2G Commit-Reveal `Rah-Veer`, zero-biometric admission, and `24h/48h eDAR` SLA clocks).

## 2. Problem & The Secret (Thiel 0→1 Wedge)
- **National & Odisha Harm:** MoRTH *Road Accidents in India 2025* (mid-Dec 2026): **5,03,945** accidents, **1,84,769** deaths, severity **36.7** (up from 36.3 in 2024, 21.6 in 2005). Odisha 2025: **12,782** accidents, **6,483** deaths (+5.6%), severity **50.7** (**+38.1% deadlier** than India 2025!). 2W riders = **48.1%** Odisha (**47.7%** India); pedestrians = **20.4%** India. Sundargarh (#84 MoRTH top-100; 2024: 902 crashes / 521 deaths; 2023–25 cumulative: 1,515 deaths per Dept data) & Khordha (2025: 954 crashes / 276 deaths) are beachhead pilots. *(Note: reconcile 2025 Assembly district reply `622/394` with CDMO/eDAR before live pilot.)*
- **The Secret:** India *already* passed the funding laws (`PM-RAHAT` ₹1.5L/7d cashless on 13 Feb 2026; `Rah-Veer` ₹25k on 21 Apr 2025; Odisha `108` SOP on 10 Dec 2026 opening ~789 GJAY private hospitals strictly for RTAs; 24×7 `Arogya Mitra` desks; `30k Rakshak` volunteers). **People still die in the 67.7% inter-hospital referral loop because no low-bandwidth wire connects a stranger's 2G phone → a live CT-ready hospital (avoiding Odisha's prohibited `108` secondary transfer) → a 24h/48h police `eDAR` authentication clock.**

## 3. Target Users (Personas Summary)
- **P-01** — Rural/Highway Bystander (2G keypad phone, low literacy, Odia speaker, fears summons; e.g., NH-143 dhaba owner)
- **P-02** — Crash Victim & Family (2W rider/pedestrian; needs cashless `PM-RAHAT` ₹1.5L/7d, zero gate deposit, hospital clarity)
- **P-03** — `108` EMRI Paramedic (needs unambiguous CT-ready destination bypassing secondary-transfer traps)
- **P-04** — Hospital `Arogya Mitra` (PMAM) 24×7 Help-Desk Clerk (existing paid role; 1-tap ACK + pre-filled `TMS 2.0` draft — zero added ER-nurse clicks!)
- **P-05** — ER Trauma Physician (non-diagnostic pre-arrival MOI/AVPU notice 20–60m early)
- **P-06** — Local Police Station SI (`eDAR` officer; 2-min verification before `24h/48h` deadline expires)

## 4. Feature Registry (`F-xx` + MoSCoW)
| ID | Feature | MoSCoW | MVP (Hackathon 95.5h) | v1 (90-Day Pilot) | Owner |
|---|---|---|---|---|---|
| **F-01** | 2G Missed-Call / Odia IVR / ASCII `<160B` SMS Ingress (`RS2`) | Must | Real codec + local webhook simulator | Exotel DLT + `112` trunk | Rishabh |
| **F-02** | `DIGIPIN` 4m×4m Encoder/Decoder (Apache 2.0) | Must | Real (`INDIAPOST-gov/digipin` spec) | Same + `Android ELS` (`112`) | Suraj |
| **F-03** | Pre-Cached `<50 KB` 4-Icon Field PWA (repeat `Rakshak`/EMT) | Must | Working local PWA | Installed via QR at dhabas/tolls | Anuj |
| **F-04** | Dual-Mode `SHA-256` Commit-Reveal `Rah-Veer` Receipt + `5/yr` Cap | Must | Real crypto + tamper test suite | State portal + DigiLocker/PFMS | Rishabh |
| **F-05** | Capability-Gated `ETDC` Trauma Router + Dec 2026 Transfer-Ban Guardrail | Must | Real algorithm on Sundargarh/Khordha seed | Live OSRM + traffic feed | Suraj |
| **F-06** | `Arogya Mitra` (PMAM) 1-Tap ACK (`90s` web / `180s` SMS) + 4h TTL Heartbeat | Must | Working Desk UI + freshness decay | Live SMS/WhatsApp + IVR fallback | Anuj |
| **F-07** | Zero-Biometric Arrival + `Temp-UUID → ABHA` Admission Record | Must | Implemented in DB + API | ABDM HFR/ABHA sandbox/prod | Rishabh |
| **F-08** | Pre-Filled `FHIR R4` + `eDAR` + `TMS 2.0` Draft Export | Must | Schema-validated JSON bundle | Authorized NIC/NHA API write | Rishabh |
| **F-09** | Live `24h/48h eDAR` Police-Auth SLA Countdown + `T-6h` SMS Nudge | Must | Working SI Dashboard + timer | Real PS SSO + DLT SMS | Rishabh |
| **F-10** | 2-Second Paramedic Drop-Off Check + `CT:DOWN` Audit Log | Should | Working modal + decline log | SHAS / CGRMS `14555` auto-report | Anuj |
| **F-11** | Split-Screen Dispatch Race (`Blind Nearest` vs `RAHAT-SETU`) | Must | Live interactive map race | Historical playback analytics | Anuj |
| **F-12** | `N=1,000` Discrete-Event Monte Carlo & Rule 02 Failure Sweeps | Must | Real CLI + PNG charts + JSON | Quarterly NHM audit report | Suraj |
| **F-13** | Optional Bhashini Odia ASR Adapter + 4-Tap Icon Fallback | Could | Adapter + noisy-WER test bench | Production Dhruva WSS/REST | Suraj |
| **F-14** | Tamper-Evident Hash-Chained Audit Timeline (`CERT-In` 180d) | Must | PostgreSQL/SQLite chain verifier | WORM S3 Object Lock `ap-south-1` | Rishabh |
| **F-15** | Family Odia SMS Care-Location Card | Should | Simulated SMS preview card | Live DLT transactional header | Anuj |
| **F-16** | `NAADI-108` Pre-Positioning Hotspot Overlay (black-spot staging) | Could (v2) | Roadmapped | Phase-2 pilot module | Suraj |
| **F-17** | `Bipad Bandhu` + `Project Rakshak` Volunteer Alert Ring | Won't (MVP) | Documented integration seam | Phase-2 (`v2`) | — |
| **F-18** | `BIPAD-MESH` 865 MHz LoRa Dead-Zone Milepost | Won't (MVP) | Documented failure fallback | Koraput/Koida forest corridors | — |

## 5. Core Entities (`E-xx`)
- **E-01** `incidents` (`incident_id`, `commit_hash`, `msisdn_hmac`, `ingress_mode`, `geo_point`, `digipin`, `triage_flags`, `severity_tier`, `reveal_state`, `reveal_tries`, `sla_due_at`, `edar_status`)
- **E-02** `hospitals` (`hospital_id`, `district_code`, `ownership`, `geo_point`, `has_ct_24x7`, `has_icu`, `has_blood_bank`, `trauma_team`, `icu_free`, `ct_queue_min`, `gjay_empanelled`, `pmrahat_active`, `last_pulse_at`, `trust_score`)
- **E-03** `dispatch_offers` (`offer_id`, `incident_id`, `hospital_id`, `etdc_min`, `skip_reason`, `channel`, `status`, `offered_at`, `acked_at`)
- **E-04** `audit_events` (`seq_id`, `incident_id`, `actor_role`, `event_type`, `payload_hash`, `prev_hash`, `recorded_at`)
- **E-05** `rahveer_claims` (`claim_id`, `incident_id`, `commit_hash`, `msisdn_hmac`, `dec_status`, `year_seq`, `verified_at`)
- **E-06** `paramedic_verifications` (`verif_id`, `incident_id`, `hospital_id`, `ct_worked`, `turned_away`, `notes_code`, `submitted_at`)
- **E-07** `edar_packets` (`packet_id`, `incident_id`, `tms_treatment_id`, `fhir_bundle_json`, `auth_window_hr`, `authenticated_by`, `authenticated_at`)
- **E-08** `sms_deliveries` (`msg_id`, `incident_id`, `frame_type`, `direction`, `ascii_bytes`, `status`, `created_at`)
- **E-09** `users_roles` (`user_id`, `role`, `org_id`, `district_code`, `auth_subject`, `active`)
- **E-10** `sim_runs` (`run_id`, `seed`, `n_crashes`, `stale_rate`, `speed_mult`, `median_saved_min`, `trap_rate_pct`, `metrics_json`)

## 6. API Surface (`API-xx` — Base Path `/v2`)
- **API-01** `POST /v2/incidents/commit` — Register crash commitment (GW mTLS / PWA, `Idempotency-Key`)
- **API-02** `POST /v2/sms/inbound` — Parse GSM-7 ASCII `<160B` (`2G-TXT`, `RV-SMS`, `AK`), strip raw PIN
- **API-03** `POST /v2/routing/etdc` — Rank candidate hospitals with capability gate & transfer-ban penalty
- **API-04** `POST /v2/hospitals/{id}/ack` — `Arogya Mitra` accept/decline (`90s` web / `180s` SMS cascade)
- **API-05** `POST /v2/hospitals/{id}/pulse` — 1-tap shift heartbeat (4h TTL freshness decay)
- **API-06** `POST /v2/incidents/{id}/reveal` — Single-use atomic `Rah-Veer` reveal (`reveal_tries ≤ 5`)
- **API-07** `POST /v2/incidents/{id}/verify-dropoff` — 2s paramedic check (`CT` working / turn-away flag)
- **API-08** `POST /v2/edar/{id}/authenticate` — Police SI authentication before `24h/48h` SLA lapse
- **API-09** `GET /v2/fhir/{id}/bundle` — Export NRCeS `FHIR R4` + `eDAR` + `TMS 2.0` JSON bundle
- **API-10** `GET /v2/audit/{id}/timeline` — Verify & return hash-chained event trail
- **API-11** `GET /v2/hospitals` — List seeded Sundargarh/Khordha hospitals with live/freshness status
- **API-12** `GET /v2/health` — Liveness, DB check, `mdsw_boundary: logistics_only` metadata

## 7. Tech Stack (Verified Stable — December 2026)
| Layer | Choice | Version | Licence | Notes |
|---|---|---|---|---|
| Language (API/Sim) | Python | `3.11+` (`3.12` rec.) | PSF | Matches `digipinpy`, FastAPI, SciPy/NumPy |
| Backend Framework | FastAPI + Pydantic v2 + Uvicorn | `0.168.x` | MIT | OpenAPI 3.1 auto-gen, async |
| Frontend / Console | React + TypeScript (`apps/web` 4-view console) · Vanilla TS (`apps/field-pwa` `<50 KB` gz) | `19.3.1` / `5.x` | MIT | 4-view ops console + ultra-light offline PWA |
| Build Tool | Vite (Rolldown bundler) | `8.4.5` | MIT | Fast local HMR & tiny PWA bundle |
| Styling | Tailwind CSS | `4.3.5` | MIT | CSS-first `@theme` matching CoERS palette |
| Maps & Routing | MapLibre GL + OSRM (fallback Haversine/matrix) | `4.x` / `5.x` | BSD-3 / BSD-2 | Offline-safe local corridor GeoJSON |
| Database (MVP / Prod) | SQLite `3.46+` (MVP zero-config) · PostgreSQL + PostGIS (Prod) | PG `16–19.0` · PostGIS `3.7.0` | PD / PG / GPLv2 | RDS PG `16–18` parity checked |
| Geocoding | `INDIAPOST-gov/digipin` / `digipinpy` | spec v1 | Apache 2.0 | Verified Dak Bhawan `39J-49L-L8T4` |
| Health Interop | NRCeS `FHIR R4` Bundle schema | `R4 (4.0.1)` | Open | Validated JSON export (no prod PHI) |
| ASR (Optional) | Bhashini Dhruva API (`IndicConformer` Odia `or`) | cloud API | Open/Govt | Online-only; 4-tap icon fallback |
| Testing | pytest + Vitest + Playwright | latest | MIT | Unit + crypto tamper + E2E demo |
| CI/CD | GitHub Actions + Ruff + ESLint + pip-audit | — | MIT | Real YAML in `.github/workflows/` |
| Hosting (Prod) | AWS Mumbai (`ap-south-1`) / NIC MeghRaj | — | Commercial | India data residency (`DPDP` / `CERT-In`) |

## 8. AI / Rule Models (`M-xx`)
- **M-01** — Deterministic `ETDC` Heuristic Scorer *(non-ML, auditable, clinician-tunable — keeps MVP **100% outside `CDSCO/MD/GD/MDSW/01/2026`**!)*
- **M-02** — Optional Bhashini `IndicConformer` Odia ASR (`sourceLanguage: "or"`, online-enhanced only; baseline IWSLT-like WER `~15–45%` under noise → mandatory 4-tap icon fallback!)
- **M-03** — Optional Indicative Rule-based MIST Text Normalizer *(extracts structured non-diagnostic `M/H/B/U` tags from transcript; zero clinical diagnosis!)*

## 9. Non-Goals (Out of Scope by Design)
- **NO** clinical diagnosis, TBI severity prediction, or autonomous medical triage (`CDSCO/MD/GD/MDSW/01/2026` non-MDSW boundary).
- **NO** general navigation, parking, or traffic-flow optimization (explicitly disqualified by Unstop).
- **NO** mandatory smartphone app or biometric/facial gate check for bystanders/victims (zero cold-start + honours `PM-RAHAT` biometric rollback!).
- **NO** live unapproved writes to production NIC `eDAR`, NHA `TMS 2.0`, EMRI CAD, or PFMS APIs in the hackathon MVP (cleanly mocked adapters with schema validation!).
- **NO** custom roadside hardware for MVP (`BIPAD-MESH` 865 MHz LoRa is strictly Phase-2 roadmap for forest dead zones).

## 10. Top Risks (`R-xx`)
- **R-01** Stale hospital CT/ICU flag at 2 AM → TTL 4h decay + 10s voice confirm + paramedic check.
- **R-02** Zero-bar forest/ghat dead zone → `sms:` queues until 2G; Phase-2 LoRa milepost.
- **R-03** Private hospital `CT:DOWN` gaming → logged `DECLINE` triggers monthly NHM GJAY audit.
- **R-04** Staged/collusive `Rah-Veer` claim → 3-party quorum + `msisdn_hmac` `5/yr` cap + DEC review.
- **R-05** `CDSCO` scope creep if phrasing sounds diagnostic → lock intended-use wording to logistics only.
- **R-06** Noisy highway Odia ASR → optional layer only; 4-tap icons finish `<6s`.
- **R-07** Hospital gate refusal despite active map → instant reroute + SHAS/CGRMS `14555` audit log.
- **R-08** SMS/IVR DLT wallet drain → operator rate limit + token bucket + ASCII GSM-7 only.
- **R-09** Real Odisha hospital data gaps → OSM Overpass + verified top 15–25 Sundargarh/Khordha sites, clearly labelled `SIMULATED_SEED` for live beds/CT.
- **R-10** Police `eDAR` staffing bottleneck → pre-filled `DIGIPIN`/geo/`TMS 2.0` row + `T-6h` nudge cuts verification to ~2 min.
- **R-11** 2G SMSC gateway logging raw PIN → gateway strips PIN in-memory after computing peppered `SHA-256`; TLS desk primary for reveal.
- **R-12** Hackathon clock overrun (`~95h` left) → cut `F-13`/`F-16` first; freeze MVP at H72 (`26 Dec 00:00 IST`).

## 11. Hackathon Constraints
- **Event:** Road Safety Innovation Challenge & Hackathon 2027 (CoERS/RBG Labs, IIT Madras × PanIIT Odisha Summit 2027)
- **Team:** **Team Savyasachi** (3 members) — **Rishabh Shah (Lead)**, **Suraj Saggam**, **Anuj Pethe**
- **Deadline:** **26 Dec 2026, 11:59 PM IST** *(target upload: **21:00 IST**)* · Shortlist: **28 Dec 2026** · Final online pitch: **1st week Jan 2027** · Felicitation: **9 Jan 2027** (Mayfair Sanctuary, Bhubaneswar)
- **Evaluation Weights (100%):** Road safety impact `25%` · PoC `20%` · Novelty `10%` · Technical soundness `10%` · Problem/evidence `10%` · Feasibility/pilot `10%` · Demo video `10%` · Scalability/cost `5%`
- **Deliverables:** Idea Submission (`DOCX`/`PDF`) · Repo ZIP on Google Drive w/ 8-section `README.md` · Demo Video (`≤2:00`, `20s/70s/30s`) · Pitch Deck (`≤10 slides`, `PDF`/`PPTX`, `<50 MB`, **Novelty first**)
