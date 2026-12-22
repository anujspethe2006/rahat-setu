# ROADMAP — Hackathon to Pan-Odisha & BIMSTEC Scale (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [HACKATHON_PLAN](../00-overview/HACKATHON_PLAN.md) · [GTM](../07-business/GTM.md) · [FEATURES](FEATURES.md) · [COST](../05-ops/COST.md)

---

## 1. Visual Timeline

```mermaid
flowchart LR
    M0["Hackathon Sprint<br/>23–26 Dec 2026<br/>(MVP Freeze H72)"] --> M1["Shortlist & Final<br/>28 Dec 2026 – 9 Jan 2027<br/>(Bhubaneswar Summit)"]
    M1 --> M2["Day 0–30: Legal & Data<br/>Feb 2027<br/>(Sundargarh CDMO + DLT)"]
    M2 --> M3["Day 31–60: Shadow Pilot<br/>Mar 2027<br/>(NH-143 Dry Runs)"]
    M3 --> M4["Day 61–90: Live Pilot<br/>Apr–May 2027<br/>(DPDP Ph3 13 May Ready)"]
    M4 --> M5["Month 6: Twin-District<br/>Jun–Sep 2027<br/>(Khordha + Audit)"]
    M5 --> M6["Year 1: State Scale<br/>Oct–Dec 2027<br/>(30 Dists, Rs 50.45L/yr)"]
```

---

## 2. Phase-by-Phase Plan

### Phase 0 — Hackathon MVP (23 Dec – 26 Dec 2026 · 95.5h Sprint)
- **Objective:** Reproducible offline-first PoC matching 100% of CoERS evaluation criteria (`25%` Impact · `20%` PoC · `10%` Novelty · `10%` Soundness · `10%` Evidence · `10%` Feasibility · `10%` Demo Video · `5%` Scale/Cost).
- **Milestones:**
  - `H12` (23 Dec): Seeded Sundargarh/Khordha GeoJSON, `digipin`, GSM-7 codecs (`80/38/32/65/62B`), `commit_reveal.py`, `router.py` unit-tested.
  - `H30` (24 Dec): FastAPI + SQLite, `FHIR R4`/`eDAR`/`TMS 2.0` export, `24h/48h` SLA timer, `sim_benchmark.py` (`N=1,000`).
  - `H54` (25 Dec): Offline React console + `<50 KB` 4-icon PWA + Dispatch Race (`F-11`) end-to-end clickthrough.
  - `H72` (26 Dec 00:30 IST): **MVP Freeze** + Rule 02 failure sweeps + 8-section `README.md` + fresh-clone check.
  - `H88`–`H92.5` (26 Dec 21:00 IST): Video (`≤2:00`), Pitch Deck (`≤10 slides`, Novelty first), Idea Doc uploaded **3h early**.
- **Key Dates:** Shortlist **28 Dec 2026** · Final Online Pitch **1st week Jan 2027** · Felicitation **9 Jan 2027** (Mayfair Sanctuary, Bhubaneswar — PanIIT Odisha Summit 2027).

### Phase 1 — Days 0–30: Partnerships, Reconciliation & Rails (Mid-Jan – Mid-Feb 2027)
- **Partnerships:** Formalize discovery letter / MoU scope with **Commerce & Transport Dept, Odisha** *(Principal Sec. Shri N.B.S. Rajput, IAS)*, **NHM / SHAS Odisha** (`108` EMAS & GJAY), **Odisha Police (`eDAR`)**, and **CoERS IIT Madras** *(building on the 23 Dec 2024 Odisha–IITM MoU)*.
- **Deliverables:**
  - Reconcile Sundargarh 2025 district crash counts (`902/521` vs Assembly `622/394`, `OQ-01`) directly with CDMO/`eDAR`.
  - Complete physical verification of **15–25 Sundargarh hospitals** (CT 24×7, ICU, blood bank, GJAY code, PMAM contact) replacing `SIMULATED_SEED`.
  - Procure **TRAI DLT Principal Entity** (`₹5,900` incl. GST), transactional SMS headers, and Exotel pilot trunk (`₹25,744/yr` est.).
  - Stand up AWS `ap-south-1` (Mumbai) staging environment (`PG 16 + PostGIS 3.7.0`, TLS 1.3, S3 WORM `180d`).
- **Exit Gate:** Written Letter of Intent (LoI) with Collector Sundargarh / SHAS Odisha + live sandbox DLT test SMS.

### Phase 2 — Days 31–60: Shadow Pilot & Field Training (Mid-Feb – Mid-Mar 2027)
- **Objective:** Run parallel "shadow mode" routing on **NH-143** (Lahunipara → Bonai → Rajamunda → Rourkela) alongside live `108` dispatch — zero disruption to existing medical commands.
- **Deliverables:**
  - Deploy 1-page Odia laminated SOP cards + QR stickers for `<50 KB` PWA (`F-03`) at **40–50 pilot dhabas & toll plazas** (first wave of 200).
  - Train **40 hospital `Arogya Mitra` desks** (shift pulse + `90s` web / `180s` SMS `AK`) and **25 PS `eDAR` officers** (`SL` nudges).
  - Complete **30-day shadow audit** comparing Blind Nearest vs `RAHAT-SETU` recommendations; tune `T_admin` and monsoon speed multipliers (`M-01`).
  - Pass external security pen-test + draft `DPIA` (`PRIVACY.md`).
- **Exit Gate:** Shadow-mode false-positive CT recommendation rate `<5%`; ≥85% PMAM shift pulse freshness (`<4h`); zero critical pen-test findings.

### Phase 3 — Days 61–90: Controlled Live Pilot — Sundargarh (`v1.0`) (Mid-Mar – May 2027)
- **Objective:** Go live for NH-143 trauma alerts with real 2G/IVR ingress, real PMAM ACKs, and live `24h/48h eDAR` SLA countdowns — **aligned strictly ahead of `DPDP Rules 2025` Phase 3 (13 May 2027)**!
- **Deliverables:**
  - Live `Exotel` missed-call/Odia IVR + `38 B` SMS (`F-01`) for Lahunipara/Bonai/Rajamunda stretch.
  - Authorized sandbox/API export checks with NIC `eDAR` and NHA `TMS 2.0` (`F-08`).
  - Measure real `ΔT_def`, secondary-transfer avoidance count, `eDAR` on-time %, and `CT:DOWN` decline logs (`F-10`).
  - Publish transparent 90-day **Pilot Audit Report** including failure modes (`Rule 02`).
- **Exit Gate:** **≥85% `eDAR` auth on time**, **≥90% PMAM ACK <90s/180s**, **<10% gate mismatch**, zero unresolved security/privacy incidents.
- **Pilot Cost Basis:** **`₹3.56L/yr`** (1-district bottom-up incl. 18% GST; `₹4.62L/yr` with +30% stress buffer).

### Phase 4 — Month 6: Twin-District Expansion & `v1.5` Features (Jun – Sep 2027)
- **Geography:** Expand to **Khordha (NH-16)** — testing high-density urban/peri-urban multi-hospital contention (954 crashes / 276 deaths in 2025).
- **Capabilities:**
  - Enable live **OSRM + traffic feed** (`FF_OSRM_LIVE_ROUTING=true`).
  - Integrate production **ABDM HFR / ABHA** reconciliation (`F-07`) and **Bhashini Odia ASR** (`F-13`) with live WER telemetry.
  - Launch `200 NH-143/NH-16` dhaba QR network + short 30s Odia awareness clip highlighting real verified `Rah-Veer` `₹25,000` payouts.
  - Pilot automated **SHAS / CGRMS `14555`** ticket escalation for chronic `CT:DOWN` refusals (`R-03`, `R-07`).

### Phase 5 — Year 1: All 30 Odisha Districts & `v2.0` Ecosystem (Oct – Dec 2027)
- **State Rollout:** Scale across all **30 Odisha districts** (~789–790 GJAY private hospitals + public DHH/MCH hubs) at **`₹50.45L/yr` (`₹1.68L/district/yr`)** — **0.105%** of 1-year EMAS Ph-II (`₹479.69 Cr/yr`), break-even **`0.55 lives/yr`** at conservative 2018 baseline (`₹91.16L`/fatality)!
- **`v2.0` Modules:**
  - **`F-16` (`NAADI-108`):** Black-spot/mining-shift ambulance pre-positioning overlay using 6–9 months of verified incident data.
  - **`F-17`:** `Project Rakshak` (30,000 volunteers) + `Bipad Bandhu` (Southern Range) SMS radius-alert ring.
  - **`F-18` (`BIPAD-MESH`):** Grant-funded 865 MHz LoRa dead-zone milepost pilot in Koraput/Koida forest ghats (no cellular bars).
  - **DigiLocker / PFMS** direct `Rah-Veer` payout integration post-DEC verification.
- **Portability / Export Path (2028+):** State-agnostic DPI pack (OpenAPI 3.1 + `DIGIPIN` + `FHIR R4` + non-MDSW boundary) ready for high-severity Indian states (e.g., Rajasthan, tied #10 at `50.7`) and **BIMSTEC** neighbors via CoERS IIT-M networks.

---

## 3. Partnership Dependency Matrix

| Partner | Role | Target Engagement Window | Risk if Delayed |
|---|---|---|---|
| **Commerce & Transport Dept, Odisha** | Policy sponsor, Lead Agency, `eDAR` / `Rah-Veer` coordination | Jan 2027 | Delays district pilot charter |
| **NHM / SHAS Odisha** | `108` EMAS mandate, GJAY `Arogya Mitra` desk access, `14555` audit | Jan–Feb 2027 | Cannot access real PMAM shift pulses |
| **Odisha Police (`eDAR` / SCRB)** | SI SSO, `24h/48h` authentication workflow, DEC review | Feb 2027 | `F-09` stays SMS-only (`SL` frame) |
| **CoERS / RBG Labs, IIT Madras** | Academic validation, `iRAD`/`TARA`/`Sanjaya` alignment, audit methodology | Dec 2026–Mar 2027 | Reduces national portability credibility |
| **Exotel / Telecom DLT Operator** | Missed-call, Odia IVR, transactional SMS (`<160 B`) | Feb 2027 | Blocks live `F-01` (`2G` ingress) |
| **NIC / NHA (ABDM)** | Sandbox/prod APIs for `eDAR`, `TMS 2.0`, HFR/ABHA | Mar–Jun 2027 | `F-08` runs in downloadable JSON draft mode |
