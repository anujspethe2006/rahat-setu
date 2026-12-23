<div align="center">

# 🚑 RAHAT-SETU v2.1

### *No hospital door stays closed in the Golden Hour.*

**Capability-gated trauma routing · Zero-app 2G emergency trigger · `PM-RAHAT` 24h/48h `eDAR` SLA bridge · Anti-hijack `SHA-256` Commit-Reveal `Rah-Veer` receipt**

[![Hackathon](https://img.shields.io/badge/IIT%20Madras%20CoERS-Road%20Safety%20Hackathon%202027-1E3A8A?style=for-the-badge)](https://coers.iitm.ac.in/road-safety-hackathon-2027/)
[![Theme](https://img.shields.io/badge/Theme%2003-Emergency%20Care%20That%20Saves%20Crash%20Victims-F59E0B?style=for-the-badge&labelColor=071030)](https://unstop.com/hackathons/road-safety-innovation-challenge-and-hackathon-2027-iit-madras-1849206)
[![Team](https://img.shields.io/badge/Team-Savyasachi-06B6D4?style=for-the-badge&labelColor=071030)](#8-team-savyasachi)
[![Boundary](https://img.shields.io/badge/CDSCO%20MDSW%202026-Logistics--Only%20(Non--Diagnostic)-059669?style=for-the-badge)](docs/06-security-compliance/MEDICAL_DEVICE.md)
[![DPDP](https://img.shields.io/badge/DPDP%202023-s.7(f)%20%2B%20Zero%20Scene%20PII-2563EB?style=for-the-badge)](docs/06-security-compliance/PRIVACY.md)

**Stack:** Python `3.11+` · FastAPI `0.168.4` · React `19` · Vite `6.4.6` · Tailwind `4` · Leaflet + OpenStreetMap + OSRM · Framer Motion · SQLite WAL (`PostgreSQL 16–19` + `PostGIS 3.7` prod parity) · Apache-2.0 `DIGIPIN` · NRCeS `FHIR R4`

</div>

---

> **Prototype Status:** **SHIPPING-READY MVP (Zero Fake Boot Data)!** Features a public landing portal (`#F6F5FF` / `#2448BF` editorial grid + live Leaflet/OSM map), **zero-login 2–3 tap Helper Emergency flow** + standalone offline **`4.59 KB` gzip** Field PWA (`/pwa/`), **strict RBAC institutional login** (`scrypt` + `HS256` JWT + lockout + `403` hospital/PS isolation for `108`, `Arogya Mitra`, Police SI `eDAR`, and State Admin), **107 curated real OpenStreetMap hospitals (+ 3 public health ref anchors = 110 facilities)**, **8 real cached `OSRM` driving polylines**, `pytest` unit + RBAC security suite (**`7/7` passing**), `N=1,000` Monte Carlo sim (`data/sim_results.json`), **`73`-file `/bible`**, OpenAPI `3.1`, and CI/security workflows. Step-by-step setup, local RBAC account table, provisioning CLI, & `2:00` demo video script: **[guidelines.md](guidelines.md)**. Update final Google Drive links in [Section 7](#7-demo--pitch-links) once uploaded.

---

## 1. Theme & Problem

- **Official Theme:** **Theme 03 — Emergency Care That Saves Crash Victims** *(Road Safety Innovation Challenge & Hackathon 2027, CoERS & RBG Labs, IIT Madras × PanIIT Odisha Summit 2027)*
- **Road Users Protected:** Two-wheeler riders (**48.1%** of Odisha / **47.7%** of India 2025 fatalities), pedestrians (**20.4%** India), and rural/mining-corridor crash victims (pilot focus: **Sundargarh NH-143** and **Khordha NH-16**).

### Exact Problem Definition
In 2025, India lost **1,84,769 lives** in **5,03,945 road crashes** (severity **36.7** deaths/100 accidents, up from 36.3 in 2024 and 21.6 in 2005; *MoRTH 2025, released mid-Dec 2026*). In **Odisha**, severity reached **50.7** (**6,483 deaths / 12,782 crashes — +38.1% deadlier** than the national average).

Yet India *already* passed the funding policies:
- **`PM-RAHAT`** *(13 Feb 2026, MV Act s.162)*: **₹1.5 lakh cashless care for 7 days** — requires **police `eDAR` authentication within 24h (non-life-threatening) / 48h (life-threatening)**.
- **`Odisha 108 SOP`** *(10 Dec 2026)*: Opened **~789 GJAY/AB-PMJAY private hospitals** strictly to RTA victims — **while explicitly prohibiting `108` secondary transfers** to higher centers.
- **`Rah-Veer`** *(21 Apr 2025)*: **₹25,000** reward (max `5×/yr`, DEC + PFMS Aadhaar) — clashing with **`MV Act s.134A`** anonymity at the crash scene.

**Why victims still die in the 67.7% inter-hospital referral loop:** No low-bandwidth wire connects a bystander's **2G keypad phone** → a **live CT/ICU-ready hospital** (skipping unequipped clinics trapped by the 10 Dec 2026 ban) → a **pre-filled `eDAR` / `TMS 2.0` admission with a live 24h/48h police SLA clock** → an **anti-hijack `Rah-Veer` reward claim**.

---

## 2. Solution Overview

**RAHAT-SETU** (*Bridge to Relief*) is a **zero-citizen-hardware, non-diagnostic coordination wire** built on top of India's existing Digital Public Infrastructure (`DIGIPIN`, `ABDM/FHIR R4`, `eDAR`, `TMS 2.0`, `Android ELS` on `112`) and Odisha's **already-mandated 24×7 `Arogya Mitra` (PMAM) help desks**.

| Actor | Experience | New Hardware / Headcount? |
|---|---|---|
| **Bystander (`P-01`)** | 2G missed call → 3-key Odia IVR (or `38 B` SMS) → receives 6-digit PIN `849217`. Zero app, zero Aadhaar at scene (`s.134A`). | **Zero** |
| **Victim & Family (`P-02`)** | Zero gate biometrics (*honours `PM-RAHAT` biometric rollback*), `Temp-UUID → ABHA`, ₹1.5L/7d cashless pre-auth, Odia SMS with hospital name. | **Zero** |
| **`108` EMT (`P-03`)** | 1-line decision: *"SKIP CHC Lahunipara (No CT). → JP Hospital Rourkela (81m ETDC, CT+ICU, ACK)."* | **Zero** |
| **`Arogya Mitra` Desk (`P-04`)** | Existing paid 24×7 desk taps `ACCEPT` (`90s` web / `180s` SMS fallback); receives pre-filled `TMS 2.0` draft. **No extra ER-nurse clicks!** | **Zero** |
| **ER Trauma Physician (`P-05`)** | 20–60 min pre-arrival non-diagnostic MOI/AVPU notice (`M2, H0, B1, U1`) — CT, blood, airway team waiting at gate. | **Zero** |
| **Police SI (`P-06`)** | Pre-filled `eDAR` row (`DIGIPIN`, geo, `TMS 2.0` ID) + live `24h/48h` clock + `T-6h` SMS nudge → 2-min authentication. | **Zero** |

### Why It Advances Beyond Existing Systems (incl. `TAEI` & `iRAD`/`TARA`)
- **`108`/EMRI** uses static dispatch without live CT filtering or Odisha's `10 Dec 2026` secondary-transfer penalty.
- **`TAEI` (Tamil Nadu) + CoERS `iRAD`/`TARA`** proved hospital pre-alert registries — Odisha has **no `TAEI`**, and `TAEI` does not include `PM-RAHAT` `24h/48h` police SLA clocks, 2G keypad ingress, or anti-hijack `Rah-Veer` Commit-Reveal.
- **`GoodSAM` / `RED.Health` / `Medulance`** require smartphones, 4G, or commercial payment and lack `108`+`eDAR`+`TMS 2.0` integration.

---

## 3. How It Works

```mermaid
flowchart LR
    A["2G Bystander\n(Missed Call / Odia IVR\nor 38B SMS) OR\nPre-cached <50KB PWA"] -->|"Raw PIN stripped\nat Gateway + K_srv"| B["RAHAT-SETU Core\nFastAPI 0.168 /v2\n+ DIGIPIN (4m x 4m)"]
    B --> C["ETDC Trauma Router\nHard CT/ICU Gate +\n10 Dec 2026 Xfer-Ban Penalty\n+ 4h TTL Decay"]
    C -->|"90s web / 180s SMS"| D["Existing 24x7\nArogya Mitra (PMAM)\n1-Tap ACK"]
    D --> E["Hospital Gate\nZero Biometrics\nSingle-Use PIN Reveal\n(SHA-256 Commit-Reveal)"]
    E --> F["NRCeS FHIR R4 +\neDAR + TMS 2.0 Draft\n+ Live 24h/48h Police Clock"]
    F --> G["SI Authenticates\nUnlocks Days 2-7 PM-RAHAT\n& Queues Rs.25k Rah-Veer"]
```

### Core Technical Pillars
1. **GSM-7 ASCII `<160B` Wire Formats** *(Python-verified exact byte lengths — no 70-char Unicode split!)*:
   - `CR` (**80 B**): `RS2|CR|396cfedb44971d30c330a335|21.8832,84.9381|2M2KC6K2TM|M2|H0|B1|U1|T6b2ab5f0`
   - `2G-TXT` (**38 B**): `RS2 21.8832 84.9381 M2 H0 B1 U1 849217` *(gateway strips PIN immediately!)*
   - `RV-SMS` (**32 B**): `RS2|RV|OD-SNG-26-08841|849217|OK` *(no plaintext MSISDN; TLS desk primary)*
   - `AK` (**65 B**): `RS2|AK|OD-SNG-26-08841|JPRKL01|CT:Y|IC:4|OT:Y|GJ:Y|PK:Y|T6b2ab64a`
   - `SL` (**62 B**): `RS2|SL|OD-SNG-26-08841|PS:LAHN|LV:RED|REM:06H|EDAR:PEND|AUTH:1`
   - *Verified `DIGIPIN`s:* Lahunipara **`2M2-KC6-K2TM`**, Rajamunda **`2M2-K39-JPPP`** *(validated bit-for-bit against India Post Dak Bhawan `39J-49L-L8T4`).*
   - *GSM-7 extended-table note:* `|` uses 2 septets (`0x1B 0x40`), so true septet counts are `89 / 38 / 36 / 74 / 69` — all well under the `160`-septet single-SMS ceiling!
   - *Public crypto test vector:* `SHA-256("9876543210|21.8832,84.9381|1797961200|849217") = 396cfedb44971d30c330a335...` *(omits `K_srv` strictly for reproducible checking; production `Mode A` wraps with server pepper `K_srv` to block offline PIN brute-force!)*

2. **Capability-Gated `ETDC` Formula (Non-Diagnostic, Outside `CDSCO` MDSW 2026!):**
   `ETDC(h) = T_drive + T_queue + T_2nd_xfer (if cap missing) + T_admin (un-ACKed)`  
   For `(U1 | B1 | M2+H0)`, missing 24×7 CT or trauma team triggers `T_2nd_xfer = 45m private wait + T_drive(h → tertiary)`, modelling Odisha's **10 Dec 2026 `108` secondary-transfer ban**.

3. **Hash Commit-Reveal `Rah-Veer` Security:** Stops bearer-token insider theft, replay attacks (`UNIQUE(commit_hash)`), offline PIN cracks (`K_srv` + `reveal_tries ≤ 5`), and multi-claim abuse (`msisdn_hmac` `5/yr` cap).

---

## 4. Setup & Run (Single Command, 100% Offline!)

Full walkthrough & mobile testing guide: **[guidelines.md](guidelines.md)**.

```powershell
# 1. Backend deps + automated unit/security tests + N=1,000 Monte Carlo sim
python -m pip install -r services/api/requirements.txt
python -m pytest tests/unit tests/security -v
python -m services.sim.sim_benchmark --crashes 1000 --seed 20261223

# 2. Build standalone offline Field PWA (<50 KB gzip) + typecheck/build React shipping portal
cd apps/field-pwa; npm install; npm run build; cd ../..
cd apps/web; npm install; npx tsc --noEmit; npm run build; cd ../..

# 3. Launch everything together on http://localhost:8000/ (PWA at /pwa/, Swagger at /docs)
#    (Manage institutional RBAC accounts with: python scripts/bootstrap_accounts.py --list)
python -m uvicorn services.api.app.main:app --port 8000
```

---

## 5. Data, Open Standards & Credits (`Rule 01`)

| Source / Component | Licence / Basis | Real vs. Simulated in MVP |
|---|---|---|
| **MoRTH *"Road Accidents in India 2025"* & Odisha 2025 stats** | Public Govt Data | **REAL** (cited w/ 2024 baseline on CoERS page) |
| **India Post `DIGIPIN` (`INDIAPOST-gov/digipin`)** | Apache 2.0 | **REAL** encoder/decoder (Dak Bhawan verified) |
| **Sundargarh & Khordha hospital locations** | OSM Overpass (`ODbL`) | **REAL** (`107` curated `osm_id` rows + `3` ref anchors = `110`) · Initial CT/ICU flags live-updateable via PMAM login (`capacity_verified=false` until verified) |
| **OSRM / road routing matrix** | BSD-2 / OSM `ODbL` | **REAL** cached `OSRM` driving polylines (8 NH-143/NH-16 corridors) + live OSRM fallback + monsoon multipliers |
| **NRCeS `FHIR R4` (`4.0.1`)** | Open National Standard | **REAL** JSON schema validation · Mocked NIC `eDAR` / NHA `TMS 2.0` writes |
| **Bhashini Odia ASR (`IndicConformer`, optional)** | Govt DPI (Dhruva) | Optional online hook · **Fallback:** 4-tap icon cards (`<6s`) |
| **`TRAI DLT` / `Exotel` / `PFMS` / `112 ELS`** | Commercial / Govt APIs | Local webhook & mock adapters in MVP (production specs in [INTEGRATIONS.md](docs/03-engineering/INTEGRATIONS.md)) |

---

## 6. Results & Honest Failure Modes (`Rule 02`)

### A. Worked 3-Hospital `ETDC` Example — NH-143, Lahunipara (`21.8832°N, 84.9381°E`)
*(Road distance Lahunipara → Rourkela ~53–54 km; loaded ALS drive, queue, and admin minutes are **illustrative** until CDMO Sundargarh field validation.)*

| Facility | Drive | CT Queue | 2nd Xfer Trap | Admin | **`ETDC`** | Decision |
|---|---:|---:|---:|---:|---:|---|
| **CHC Lahunipara** *(Blind Nearest)* | 6 m | 10 m | **+115 m** | 15 m | **`146 m`** | **REJECT (`108` transfer trap!)** |
| **RGH / Hi-Tech Campus** *(same complex)* | 70 m | 38 m | 0 m | 18 m | **`126 m`** | BACKUP #2 *(`-25m` at 18m Q; `-7m` at 0m Q)* |
| **JP Hospital, Dandiapali** *(307-bed, 128-slice CT)* | 75 m | 6 m | 0 m | 0 m | **`81 m`** | **WINNER (`-65 m` vs blind!)** |

### B. `N = 1,000` Monte Carlo Simulation Results (`seed = 20261223`, `SIMULATED_MONTE_CARLO`)
![Monte Carlo Benchmark](docs/assets/sim_benchmark.png)

*Reproducible via `python -m services.sim.sim_benchmark --crashes 1000 --seed 20261223` (`70%` Sundargarh / `30%` Khordha synthetic crashes, `8%` unexpected CT outages; **modeled ETDC proxy, NOT a clinical trial**).*

| Stale Data | Speed Multiplier | Blind Mean ETDC | RAHAT-SETU Mean ETDC | Mean Saved | Median Saved (95% CI) | Severe Trap Rate (`Blind → RS`) |
|---:|---:|---:|---:|---:|---:|---:|
| 0% (Fresh) | 1.0× (Dry) | 94.4 m | 53.1 m | **41.3 m** | 36.7 m `[27.1, 47.2]` | `72.9% → 0.0%` |
| **20% (Realistic)** | **1.0× (Dry)** | **94.1 m** | **53.9 m** | **40.2 m** | **36.1 m `[23.7, 45.6]`** | **`72.5% → 0.5%`** |
| 20% | 0.6× (Monsoon) | 124.7 m | 79.8 m | **44.9 m** | 35.9 m `[22.3, 48.3]` | `73.2% → 0.3%` |
| 40% (Degraded) | 1.0× (Dry) | 94.3 m | 55.4 m | **38.9 m** | 34.9 m `[23.5, 43.5]` | `73.4% → 1.5%` |
| 40% (Worst) | 0.6× (Monsoon) | 125.8 m | 81.7 m | **44.1 m** | 35.2 m `[21.6, 45.1]` | `73.8% → 2.2%` |

### C. Where `RAHAT-SETU` Fails — Honest Boundary Table (`Rule 02`)
| Failure Condition | What Breaks | Mitigation Built Into v2.1 |
|---|---|---|
| **Stale hospital state (2 AM outage)** | Wrong CT flag sends EMT to down scanner | `exp(-λΔt)` decay after 4h missed ping → 10s voice confirm + paramedic check (*sweep at `0/20/40%` stale rates*) |
| **Total zero-bar dead zone (forest ghats)** | Live SMS/IVR cannot exit until 2G bar returns | Native `sms:` queues automatically; Phase-2 `BIPAD-MESH` 865 MHz LoRa milepost |
| **Noisy highway Odia ASR (horns/rain)** | Open IndicConformer baselines show ~15–45% WER on noisy/IWSLT-like Odia | Bhashini is **optional online-only**; 4 visual icon cards finish in `<6s` at any noise level |
| **Monsoon / coal-truck slowdowns** | Free-flow ETAs underestimate rural travel time | Sensitivity benchmark at `-20%` and `-40%` rural speed multipliers |
| **Hospital gate refusal despite map** | Software cannot unlock a physical gate | 1-tap EMT turn-away log → instant reroute + monthly SHAS / CGRMS `14555` audit |
| **Staged / collusive `Rah-Veer` claim** | Commit-reveal stops *insider theft*, not fake crashes | Mandatory 3-party quorum (helper + ER + police `eDAR`) + DEC + CCTV + `msisdn_hmac` `5/yr` cap |

### C. Bottom-Up Unit Economics *(Python-verified, incl. 18% GST, `1 USD = ₹92.78`)*
- **1-District Pilot:** **`₹3,55,644 / yr` (`₹3.56L`)** *(+30% stress: `₹4.62L`)* — **7.29× cheaper** than one Odisha `108` ambulance (`₹25.93L`).
- **30-District State Scale:** **`₹50,44,874 / yr` (`₹1.68L / dist / yr`)** — **0.105%** of 1-yr EMAS Ph-II (`₹479.69 Cr/yr`).
- **Break-even (conservative 2018 baseline `₹91.16L`/life):** **`0.55 lives / yr`** (**0.0085%** of Odisha's `6,483` deaths!).

---

## 7. Demo & Pitch Links
- **Demo Video (`≤2:00`, `20s/70s/30s`):** `[Google Drive link — add before 26 Dec 2026, 21:00 IST]` *(shot script: [PITCH.md](docs/00-overview/PITCH.md))*
- **Pitch Deck (`10 slides`, `<50 MB`, Novelty first):** [RAHAT-SETU_Pitch_Deck_Savyasachi.pdf](../deliverables/RAHAT-SETU_Pitch_Deck_Savyasachi.pdf) · [PPTX](../deliverables/RAHAT-SETU_Pitch_Deck_Savyasachi.pptx)
- **Idea Submission (`8 CoERS fields`):** [RAHAT-SETU_Idea_Submission_Savyasachi.pdf](../deliverables/RAHAT-SETU_Idea_Submission_Savyasachi.pdf) · [DOCX](../deliverables/RAHAT-SETU_Idea_Submission_Savyasachi.docx)
- **Live OpenAPI 3.1 Contract:** [api/openapi.yaml](api/openapi.yaml)

---

## 8. Team Savyasachi
| Member | Role | Ownership |
|---|---|---|
| **Rishabh Shah (Lead)** | Product, Backend & Security | Architecture, FastAPI `/v2`, `sms_codec.py`, `commit_reveal.py`, `FHIR R4`/`eDAR`/`TMS 2.0`, SLA clock, docs & submission |
| **Suraj Saggam** | Geospatial, Routing & Simulation | `DIGIPIN`, `etdc_router.py`, Sundargarh/Khordha OSM+SHAS seed, `N=1,000` Monte Carlo & Rule 02 sweeps, Odia ASR eval |
| **Anuj Pethe** | Frontend, PWA & Demo Craft | `React 19.3` + `Tailwind 4.3` 4-view Ops Console, `<50 KB` Field PWA, `MapLibre GL` race, Pitch Deck visuals & `2:00` video |

---

## Documentation Index
Start with **[MAP.md](MAP.md)** for the full 70+ file navigation tree. Key entry points:
- [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) — Single source of truth (`F-xx`, `E-xx`, `API-xx`, `M-xx`, `R-xx`)
- [PRD.md](docs/01-product/PRD.md) · [COMPETITIVE_ANALYSIS.md](docs/01-product/COMPETITIVE_ANALYSIS.md)
- [ARCHITECTURE.md](docs/03-engineering/ARCHITECTURE.md) · [API_SPEC.md](docs/03-engineering/API_SPEC.md) · [DATA_MODEL.md](docs/03-engineering/DATA_MODEL.md)
- [THREAT_MODEL.md](docs/06-security-compliance/THREAT_MODEL.md) · [MEDICAL_DEVICE.md](docs/06-security-compliance/MEDICAL_DEVICE.md) · [COMPLIANCE.md](docs/06-security-compliance/COMPLIANCE.md)
- [HACKATHON_PLAN.md](docs/00-overview/HACKATHON_PLAN.md) · [COST.md](docs/05-ops/COST.md) · [PITCH.md](docs/00-overview/PITCH.md)

## Licence
Open-source **MIT** for Team Savyasachi original code (documentation **CC BY-SA 4.0**). Third-party components retain their original licences (`Apache 2.0` `DIGIPIN`, `ODbL` OpenStreetMap, `BSD-2` OSRM).
