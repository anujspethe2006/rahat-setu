# VISION — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [PROJECT_BRIEF](PROJECT_BRIEF.md) · [PITCH](PITCH.md) · [IMPACT](../07-business/IMPACT.md) · [ROADMAP](../01-product/ROADMAP.md) · [COMPETITIVE_ANALYSIS](../01-product/COMPETITIVE_ANALYSIS.md)

---

## 1. Vision & Mission

- **Vision:** *No hospital door stays closed in the Golden Hour — anywhere a road exists in India or the Global South.*
- **Mission:** Turn India's already-funded emergency laws (`PM-RAHAT`, `Rah-Veer`, `108`, `eDAR`, `Arogya Mitra` desks) into one low-bandwidth, zero-hardware, legally safe post-crash coordination wire — starting on Odisha's deadliest rural and urban corridors (`NH-143` Sundargarh and `NH-16` Khordha).
- **Guiding Tagline:** *"India already wrote the cheques. `RAHAT-SETU` is the missing wire."*

---

## 2. North-Star Metric

> **Time-to-Definitive-Care (`TTDC`) Delta & First-Drop Success Rate:** Percentage of red-tier road traffic accident (RTA) transports reaching a *verified CT- and trauma-capable hospital* on the **first drop** with an **accepted pre-arrival handshake**, *and* completing `eDAR` police authentication inside the `24h/48h` `PM-RAHAT` window.

| Metric Tier | MVP (Hackathon 92h) | v1 (90-Day Pilot — 2 Districts) | v2 (State Scale — 30 Districts) |
|---|---|---|---|
| **North Star (Primary)** | Simulated median `ETDC` delta & trap-rate drop across `N=1,000` crashes (`F-12`) | % of red-tier `108` RTA drops with zero secondary referral + `ACK` in `≤180s` | District-level `eDAR`-matched post-crash 30-day survival trend vs baseline |
| **Input Guardrail #1** | Zero `108` secondary-transfer traps on seeded `NH-143`/`NH-16` red-tier cases | `≥95%` red-tier cases routed past non-CT facilities (`F-05`) | `≥98%` compliance with Dec 2026 `108` transfer-ban SOP |
| **Input Guardrail #2** | `100%` of `Rah-Veer` commit-reveal tamper tests rejected (`F-04`) | `≥90%` `PM-RAHAT` `eDAR` packets authenticated before `24h/48h` SLA (`F-09`) | Automated monthly GJAY `CT:DOWN` audit published to SHAS |

*(Honesty note per Rule 02: Hackathon MVP reports **time-to-definitive-care proxy** on synthetic/seeded data — never claimed clinical mortality reduction until a real district-level controlled pilot runs.)*

---

## 3. 1-Year / 5-Year / 10-Year Horizon (First-Principles Picture)

```mermaid
flowchart LR
    Y0["Dec 2026: MVP (v2.1)<br/>92h PoC · N=1,000 sim<br/>Sundargarh & Khordha seed"] --> Y1["Year 1 (2027)<br/>90-Day Pilot → Odisha 30 Dist<br/>₹50.45L/yr · 866 108 fleet<br/>~789 GJAY Arogya Mitra desks"]
    Y1 --> Y5["Year 5 (2031)<br/>Pan-India DPI Layer<br/>15–28 States on PM-RAHAT/eDAR<br/>BIPAD-MESH dead zones + NAADI-108"]
    Y5 --> Y10["Year 10 (2036)<br/>BIMSTEC & Global South<br/>Open-protocol emergency rail<br/>Any 2G phone → ready ER"]
```

- **1 Year (2027 — Prove Odisha & Close the Transfer Trap):**
  - Complete the 90-day pilot in **Sundargarh** (`NH-143`/`SH-10`, rural/mining) and **Khordha** (`NH-16`, urban) under Commerce & Transport Dept + NHM/SHAS Odisha + Odisha Police.
  - Scale to all **30 Odisha districts** at **`₹50,44,874/yr`** (`₹1,68,162/district/yr` — **0.105%** of EMAS Phase-II's `₹479.69 Cr/yr`).
  - Layer `F-16` (`NAADI-108` black-spot pre-positioning) and `F-17` (`Bipad Bandhu` + `Project Rakshak` alert ring) only after core routing, `ACK`, and `eDAR` SLA discipline hold steady for 2 quarters.
  - Achieve zero `CDSCO` scope violations and full readiness for **`DPDP Rules 2025` Phase 3** (`13 May 2027`).
- **5 Years (2031 — National Public-Health & Police DPI Wire):**
  - Expand to high-severity Indian states (NH+SH corridors where 5.1% of the road network carries 58.4% of deaths) as an open, non-proprietary logistics adapter plugging into **`ERSS 112`**, **`eDAR`**, **`ABDM`**, **`TMS 2.0`**, and state trauma registries (`TAEI` in Tamil Nadu as a peer reference, not a rival!).
  - Deploy `F-18` (`BIPAD-MESH` 865 MHz LoRa mileposts) selectively on zero-cellular forest/ghat stretches (Koraput, Koida, Northeast hills) where `sms:` cannot fire.
  - Turn aggregated, anonymised turn-away and referral-loop logs (`E-06`) into evidence that guides where states fund **CT scanners, blood banks, and trauma surgeons** next — shifting from reactive routing to capital-allocation intelligence.
- **10 Years (2036 — Open Post-Crash Logistics Standard Across BIMSTEC & LMICs):**
  - Package `RS2` GSM-7 `<160B` wire specs, `Commit-Reveal` helper receipts, capability-gated `ETDC` scoring (`M-01`), and `FHIR R4` emergency handoff bundles as an open-source reference protocol for **BIMSTEC** and LMIC highway networks (Bangladesh, Nepal, Bhutan, Sri Lanka, Thailand, Sub-Saharan Africa) where 2G phones, fragmented private/public hospitals, and cashless-law bottlenecks mirror India's.

---

## 4. Core Design Principles

1. **Zero Citizen Hardware, Zero Cold-Start App:** If a rural bystander needs to download a 40 MB app on 1-bar Edge at 23:10 IST, the design has already failed. Voice/missed-call/38B SMS (`F-01`) carries strangers; the `<50 KB` PWA (`F-03`) serves repeat `Rakshak` volunteers and `108` crews.
2. **Existing Staff, Zero Added Nurse Clicks:** Never invent a new 24×7 role. Bind `1-tap ACK` (`F-06`) and `TMS 2.0` drafts (`F-08`) to the **already-funded 24×7 `Arogya Mitra` (PMAM) desk**.
3. **Logistics Only — Never Play Doctor:** Strict adherence to `CDSCO/MD/GD/MDSW/01/2026` (`M-01` deterministic, clinician-tunable rules; zero diagnostic or TBI-severity claims).
4. **Honest Failure Before Hero Slides (`Rule 02`):** Every deployment discloses stale-status risk, zero-bar dead zones, noisy Odia ASR WER, monsoon slowdowns, gate refusals, and collusive fraud — with measured sweeps, not hand-waving.
5. **Privacy Without Friction (`MV Act s.134A` × `DPDP s.7(f)`):** Zero Aadhaar or facial biometrics at the crash scene or ER gate; `Temp-UUID → ABHA` (`F-07`) and peppered `SHA-256` commit-reveal (`F-04`) protect both victim speed and Good Samaritan anonymity.
6. **Boring, Reproducible Engineering:** SQLite-to-PostGIS parity, `<160B` ASCII GSM-7 frames, Apache 2.0 `DIGIPIN`, NRCeS `FHIR R4` JSON — infrastructure that runs reliably at 3 AM in a district control room.

---

## 5. Why Now? (6 Converging 2025–2026 Triggers)

| Trigger | Verified Date / Data | Why It Unlocks `RAHAT-SETU` Today (Not 2023) |
|---|---|---|
| **MoRTH 2025 Crisis Spike** | Mid-Dec 2026 (`Road Accidents in India 2025`) | **5,03,945** crashes, **1,84,769** deaths (severity **36.7**); Odisha hit **6,483** deaths / **12,782** crashes (severity **50.7**, **+38.1% deadlier** than India) |
| **Odisha `108` Transfer-Ban SOP** | **10 Dec 2026** | Opened `~789–790` GJAY private hospitals strictly to RTA victims — **and banned `108` secondary transfers** of stable patients, making CT-blind routing immediately fatal |
| **`PM-RAHAT` Cashless Mandate** | **13 Feb 2026** (`MV Act s.162`; `S.O. 2015(E)`, `2489(E)`, `952(E)`) | Funded `₹1.5L / 7d` cashless care nationwide, but tied Days 2–7 to **`24h/48h` police `eDAR` authentication** — creating a new administrative cliff |
| **`Rah-Veer` Reward ×5 Jump** | **21 Apr 2025** | Raised Good Samaritan payout from `₹5,000` → **`₹25,000`** (`5×/yr`), multiplying both bystander incentive *and* bearer-receipt hijack/fraud pressure |
| **`CDSCO MDSW` + `DPDP` Clarity** | **21 Jul 2026** / **13 Nov 2025** (Ph3: **13 May 2027**) | Final guidance cleanly carves non-diagnostic logistics software outside MDR 2017; `DPDP s.7(f)` explicitly permits medical-emergency processing |
| **Odisha–IIT Madras MoU (2nd Anniv.)** | **23 Dec 2024** *(+ active buyer **Shri N.B.S. Rajput, IAS**, 5 Feb 2026)* | Direct institutional runway to pilot through CoERS × Commerce & Transport Dept × NHM/SHAS Odisha without cold outreach |

*(Additional public infrastructure ready today: `DIGIPIN` 4m×4m Apache 2.0 grid, `866` core Odisha `108` ambulances, `24×7 Arogya Mitra` desks, `30,000`-target `Project Rakshak` + `Bipad Bandhu` volunteers, and `Android ELS` `<50m` fused GPS on `112`.)*

---

## 6. Impact Thesis

```mermaid
flowchart TD
    A["Input: Existing Laws & Assets<br/>(PM-RAHAT ₹1.5L · 108 Fleet · 789 GJAY Desks · 2G Network)"] --> B["Intervention: RAHAT-SETU Wire<br/>(F-01..F-15: 2G Ingress + ETDC Gate + PMAM ACK + eDAR Clock)"]
    B --> C["Mechanism 1: Avoidable Delay Cut<br/>Skips CT-less traps banned by Dec 2026 SOP"]
    B --> D["Mechanism 2: Financial Certainty<br/>T-6h police nudges protect 24h/48h PM-RAHAT claims"]
    B --> E["Mechanism 3: Helper Trust<br/>s.134A anonymity + anti-hijack ₹25k Rah-Veer receipt"]
    C & D & E --> F["Outcome: Faster First-Drop Definitive Care<br/>+ Lower Inter-Hospital Referral Loop (vs 67.7% baseline)"]
    F --> G["Long-Term Impact: Lower Odisha Post-Crash Severity<br/>Break-even: 0.55 lives/yr across 30 districts (₹50.45L/yr)"]
```

If Odisha prevents just **1 avoidable fatality per year** across the entire state (out of **6,483** deaths in 2025), the state-wide system pays for itself **`1.81×`** against the conservative **2018 World Bank / MoRTH-DIMTS-TRIPP fatality cost baseline (`₹91.16L`)** — and in a 1-district pilot (`₹3.56L/yr`), **`25.63×`**. Saving **0.55 lives/yr** (`0.0085%` of Odisha's annual toll) reaches financial break-even.
