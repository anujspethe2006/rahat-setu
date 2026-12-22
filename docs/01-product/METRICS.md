# METRICS — North Star, Funnel & Event Taxonomy (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (Routing, Sim & Analytics Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](PRD.md) · [FEATURES](FEATURES.md) · [OBSERVABILITY](../05-ops/OBSERVABILITY.md) · [IMPACT](../07-business/IMPACT.md)

> **Honesty Guardrail (`Rule 02` + `CDSCO` Boundary):** In MVP (hackathon) and early pilots, **do NOT claim mortality reduction percentages as measured fact**. All MVP savings metrics are explicitly reported as **time-to-definitive-care logistics proxies** from seeded NH-143/NH-16 corridors and `N=1,000` discrete-event Monte Carlo runs (`E-10`). Clinical mortality claims require a multi-year IRB-approved retrospective study with CDMO/AIIMS/CoERS.

---

## 1. North Star Metric & Input Metrics

### North Star Metric (NSM)
**`median_etdc_saved_min` — Median Minutes Saved to CT-Ready Definitive Care**  
`ΔT_def = ETDC(blind_nearest_hospital) − ETDC(rahat_setu_accepted_hospital)`  
- **MVP Target (`F-12` sim, `N=1,000`):** **≥20 min median saved** (with 95% CI reported across `0%/20%/40%` stale rates and `1.0×/0.8×/0.6×` speed multipliers; Lahunipara worked example = **`-65m`** vs CHC trap / **`-45m`** vs un-ACKed RGH).
- **v1 Target (90-day live pilot):** **≥15 min median proxy gain** on critical `(U1 | B1 | M2+H0)` cases vs historical district referral baseline.

### Input Metric Tree
| Input Metric | Formula / Source | MVP Target | v1 Pilot Target | Owner |
|---|---|---|---|---|
| **I-01: Hospital Pulse Freshness %** | `% of E-02 hospitals with last_pulse_at ≤ 4h` | Seeded 100% / swept at 0,20,40% stale | **≥85%** (24×7 shifts) | Anuj |
| **I-02: Secondary-Transfer Trap Rate** | `critical cases routed to !has_ct_24x7 / total critical` | **<5%** (0% stale), **<15%** (20% stale) | **<5%** verified via `E-06` | Suraj |
| **I-03: PMAM Timely ACK Rate** | `E-03 ACCEPTED within 90s web / 180s SMS ÷ offered` | **100%** demo / ≥90% sim | **≥90%** | Anuj |
| **I-04: On-Time `eDAR` Police Auth %** | `E-07.authenticated_at ≤ E-01.sla_due_at` | Simulated 100% | **≥85%** (D30) → **≥92%** (D90) | Rishabh |
| **I-05: Trigger-to-Offer Latency (p95)** | `E-03.offered_at − E-01.created_at` | **<1.5s** API local | **<60s** (incl. IVR) / **<5s** (PWA) | Rishabh |
| **I-06: Commit-Reveal Tamper Block %** | `rejected attack vectors ÷ total attack tests` | **100%** (`pytest`) | **100%** | Rishabh |
| **I-07: Gate Refusal / Mismatch Rate** | `E-06 (turned_away=true OR !ct_worked) ÷ accepted` | Tracked in `F-10` | **<8%** (target **<3%** D90) | Anuj |
| **I-08: SMS Frame Compliance %** | `% of E-08 frames strictly GSM-7 ASCII <160 B` | **100%** (`80/38/32/65/62 B`) | **100%** | Rishabh |

---

## 2. Public-Sector AARRR Funnel (Adapted for Civic Emergency Systems)

| Stage | Civic Meaning (`RAHAT-SETU`) | Key Metric | v1 90-Day Sundargarh Target |
|---|---|---|---|
| **Acquisition** | Awareness of missed-call number & QR stickers | Dhabas/tolls onboarded; `Rakshak` PWA pre-cached | **50 dhabas** (D60) → **200** (M6) |
| **Activation** | First valid crash report (`2G-TXT`, IVR, or PWA) | Trigger completion `<45s` IVR / `<6s` PWA | **≥80%** call/SMS completion without drop-off |
| **Retention** | Ongoing hospital & police operational habit | Weekly active PMAM desks (`≥1` pulse/shift); PS SI SSO logins | **≥85%** desks active weekly |
| **Referral** | Trust-driven spread via verified payouts | Verified `Rah-Veer` stories shared in Odia WhatsApp groups | **≥1** verified `₹25k` payout cycle documented |
| **Revenue / Cost-Recovery** | Public-finance sustainability (`B2G` / NHM) | Cost per district-year vs Odisha `108` / fatality baseline | **≤₹3.56L/yr** pilot (`₹1.68L` state) · **0.55 lives** break-even |

---

## 3. Impact Metrics (Policy & Economic Proxy)

| Metric | Formula / Basis | Benchmark |
|---|---|---|
| **Avoided Secondary-Transfer Bounces** | Critical cases where `Blind Nearest` ≠ `RAHAT-SETU` AND `Blind` lacked `24×7 CT` | Baseline risk: **67.7%** referral rate (Puducherry PubMed study) |
| **`PM-RAHAT` Claims Protected** | Cases authenticated by police before `24h/48h` × eligible package (≤₹1.5L) | Prevents Days 2–7 claim denial |
| **`Rah-Veer` Integrity Ratio** | Valid single-use reveals passing DEC ÷ total submitted claims | Caps velocity at `5/yr` per `msisdn_hmac` (`R-04`) |
| **Cost per Life Break-Even** | `annual_cost ÷ ₹91.16L` (2018 World Bank/MoRTH-DIMTS-TRIPP conservative baseline) | **0.039 lives/yr** (1-dist `₹3.56L`) · **0.55 lives/yr** (30-dist `₹50.45L`) |
| **Fleet Replacement Leverage** | `₹25.93L` (1 Odisha `108` vehicle) ÷ district-year software cost | **7.29 pilot** or **15.42 state** district-years per ambulance |

---

## 4. Analytics Event Taxonomy (PII-Free, `DPDP`-Minimized)

> **Privacy Rule:** Zero plaintext MSISDN, Aadhaar, victim name, or 6-digit PIN may ever appear in analytics events. All actor references use `role` + `org_id` + opaque `incident_id`.

| Event Name | Trigger | Required Properties |
|---|---|---|
| `incident.committed` | `API-01` or `API-02` creates `E-01` | `incident_id`, `ingress_mode`, `digipin`, `district_code`, `severity_tier`, `flags_mask`, `deduped_bool`, `frame_bytes` |
| `incident.deduped` | Duplicate trigger within `(±500m, ±15m)` | `incident_id`, `ingress_mode`, `distance_m`, `delta_s` |
| `pwa.offline_queued` | `F-03` creates `sms:` fallback offline | `client_ver`, `flags_mask`, `bundle_kb`, `network_state` |
| `asr.fallback_triggered` | `F-13` timeout `>3s` / offline / low conf | `reason` (`OFFLINE`/`TIMEOUT`/`LOW_CONF`), `latency_ms`, `fallback_target` (`4_ICON`) |
| `routing.computed` | `API-03` returns ranked candidates | `incident_id`, `top_hospital_id`, `top_etdc_min`, `blind_hospital_id`, `blind_etdc_min`, `delta_min`, `skipped_no_ct_count`, `stale_count`, `model_ver` (`M-01`) |
| `offer.sent` | `E-03` created and dispatched | `offer_id`, `incident_id`, `hospital_id`, `rank`, `channel` (`WEB`/`SMS`), `etdc_min` |
| `offer.acked` | `API-04` returns ACCEPTED/DECLINED | `offer_id`, `hospital_id`, `decision`, `decline_reason`, `channel`, `ack_latency_s` |
| `offer.expired_cascade` | `90s` web / `180s` SMS timeout | `offer_id`, `hospital_id`, `channel`, `cascade_to_rank` |
| `hospital.pulse_updated` | `API-05` heartbeat received | `hospital_id`, `has_ct_24x7`, `icu_free`, `ct_queue_min`, `prev_age_min` |
| `admission.zero_bio_created` | `F-07` creates `Temp-UUID` | `incident_id`, `hospital_id`, `biometric_exempt` (`true`), `pmrahat_eligible` (`true`) |
| `dropoff.verified` | `API-07` submits `E-06` | `incident_id`, `hospital_id`, `ct_worked`, `turned_away`, `notes_code`, `grievance_drafted` |
| `rahveer.reveal_attempted` | `API-06` executed | `incident_id`, `outcome` (`REVEALED`/`INVALID`/`LOCKED`/`ALREADY_REVEALED`/`CAP_HOLD`), `tries_used` |
| `edar.sla_nudge_sent` | `T-6h` `SL` SMS emitted (`F-09`) | `incident_id`, `ps_code`, `severity_tier`, `remaining_min`, `frame_bytes` (`62`) |
| `edar.authenticated` | `API-08` executed | `incident_id`, `ps_code`, `decision`, `hours_to_auth`, `on_time_bool` |
| `fhir.bundle_exported` | `API-09` requested | `incident_id`, `fhir_version` (`4.0.1`), `pii_stripped_check` (`true`) |
| `audit.chain_checked` | `API-10` called | `incident_id`, `events_count`, `chain_valid`, `broken_seq_id` |
| `family.sms_previewed` | `F-15` card generated | `incident_id`, `locale` (`or`/`hi`/`en`), `hospital_id` |
| `race.demo_played` | `F-11` race started | `corridor_id`, `rgh_queue_min`, `delta_min` |

---

## 5. Dashboards (MVP vs v1)

| Dashboard | Audience | Core Panels | Refresh | Phase |
|---|---|---|---|---|
| **Ops & Dispatch Race Console** | Judges, `108` Ops, Collector | Live `Blind` vs `RAHAT-SETU` map, dual ETDC clock, sensitivity slider, `SIMULATED_SEED` badge | Real-time (local) | **MVP** (`F-11`) |
| **PMAM Desk & Pulse Board** | `Arogya Mitra` (`P-04`) | Active offer countdown (`90s`/`180s`), shift pulse (`4h` freshness bar), `FHIR R4` export | 1s timer / poll | **MVP** (`F-06`) |
| **Police `eDAR` SLA Board** | SI (`P-06`), SP District | `RED (48h)` / `AMBER (24h)` countdown queue, `T-6h` nudge log, 1-click auth | 1s timer / poll | **MVP** (`F-09`) |
| **Monthly NHM / SHAS Accountability** | NHM, SHAS, CoERS | `CT:DOWN` declines by hospital, `turned_away` count (`E-06`), `pulse_freshness %`, stale audit | Daily / Monthly | **v1** |
| **DEC `Rah-Veer` Integrity View** | District Eval Committee | `cap_exceeded_hold` queue (`>5/yr`), 3-party quorum checks, audit-chain status | Weekly | **v1** |
| **Monte Carlo / Policy Benchmark** | CoERS, Dept of Transport | `N=1,000` histogram, 95% CIs, stale-rate sweep (`0/20/40%`), speed sweep (`1.0/0.8/0.6×`) | Per release / Quarterly | **MVP CLI** (`F-12`) |
