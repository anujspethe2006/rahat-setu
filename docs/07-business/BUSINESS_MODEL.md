# BUSINESS_MODEL — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [GTM](GTM.md) · [FINANCIALS](FINANCIALS.md) · [PROCUREMENT](PROCUREMENT.md) · [IMPACT](IMPACT.md)

> **Core Economic Principle:** *Never charge a bleeding crash victim or a Good Samaritan bystander.* `RAHAT-SETU` monetises strictly as low-cost **public-health / road-safety coordination infrastructure (B2G)** backed by **CSR/grant pilot bridges**.

---

## 1. Lean Canvas

| Block | Summary |
|---|---|
| **Problem** | 1. Odisha lethality `50.7` (`6,483` dead in 2025; `+38.1%` vs India `36.7`).<br/>2. **10 Dec 2026 `108` SOP** bans secondary transfers out of GJAY clinics while routing stays CT-blind (`67.7%` referral trap).<br/>3. Stalled **`24h/48h eDAR`** police auth risks `PM-RAHAT` (`₹1.5L/7d`) denials; `Rah-Veer` (`₹25k`) clashes with `s.134A` anonymity. |
| **Customer Segments** | **Payers (B2G):** State Commerce & Transport Dept (State Road Safety Fund), NHM / SHAS Odisha (`108` EMS IT line), State Police IT.<br/>**Bridge Payers:** Mining/highway CSR (e.g., MCL), startup grants.<br/>**End Users (Free Forever):** `P-01` Bystander, `P-02` Victim/Family, `P-03` `108` EMT, `P-04` `Arogya Mitra`, `P-05` ER Physician, `P-06` Police SI. |
| **Unique Value Proposition** | *No hospital door stays closed in the Golden Hour.* Unites 2G keypad ingress, transfer-ban-aware `ETDC` routing, existing `Arogya Mitra` desks, `24h/48h eDAR` SLA nudges, and anti-hijack `Rah-Veer` receipts — for **`₹1.68L`/district/year** (`0.105%` of EMAS Ph-II). |
| **Solution (`F-01..F-15`)** | Dual ingress (`F-01`, `F-03`) → `DIGIPIN` (`F-02`) → `SHA-256` Commit-Reveal (`F-04`) → `ETDC` router (`F-05`) → `Arogya Mitra` `ACK` (`F-06`) → `Temp-UUID → ABHA` (`F-07`) → `FHIR R4`/`eDAR`/`TMS 2.0` (`F-08`) → `24h/48h` SLA (`F-09`) → audit (`F-10`, `F-14`). |
| **Unfair Advantage (Moat)** | Cross-agency operational trust & longitudinal hospital-readiness reliability dataset (`CT` actual uptime, turn-aways, `eDAR` turnaround) across public + private GJAY desks — compounding every quarter (not replicable by copying code). |
| **Channels** | Direct CoERS × IITM MoU runway (**23 Dec 2024**), Commerce & Transport Dept / SHAS pilot, `108` EMRI ops, highway **dhabas + QR stickers**, **Odia WhatsApp** `Rah-Veer` proof clips, `Project Rakshak` & `Bipad Bandhu` cohorts. |
| **Revenue Streams** | B2G annual SaaS/O&M district licence (`₹1.68L–₹2.50L/dist/yr` incl. ops buffer) · B2G integration/onboarding fee (one-time per state) · CSR corridor sponsorship · Optional Phase-2 analytics (`NAADI-108` hotspot staging, hospital capex planning) · Non-dilutive R&D grants. |
| **Cost Structure** | DLT SMS, Exotel IVR/missed call, `ap-south-1` / NIC MeghRaj hosting, training & QR kits, part-time ops FTE, STQC/CERT-In audits (**`₹3.56L`/yr pilot · `₹50.45L`/yr 30-dist Odisha**, incl. 18% GST). |
| **Key Metrics** | First-drop CT-ready rate · median `ETDC` delta · `ACK` time (`≤90s` web / `≤180s` SMS) · `% eDAR` authenticated inside `24h/48h` · `CT:DOWN` logged turn-aways · district renewal rate (`NRR`). |

---

## 2. Revenue Streams & Pricing (`₹`, Incl. 18% GST vs Ex-GST Contracting)

| Stream | Who Pays | What They Buy | Target Price (`₹`) | Margin Profile | Horizon |
|---|---|---|---|---|---|
| **R1. Pilot Service Contract** | CSR (e.g., MCL) or Dept Innovation / CoERS Grant | 90-day live pilot (2 districts: Sundargarh + Khordha), onboarding, training, audit report | **`₹3.56L`–`₹8.00L`** *(cost-plus; `₹3.56L` 1-dist annualised floor)* | Breakeven / proof | Days 1–90 |
| **R2. State B2G District Licence (Primary)** | Commerce & Transport Dept / NHM-SHAS Odisha | Managed `RAHAT-SETU` wire (cloud, DLT SMS, IVR, SLA monitoring, STQC audit, district kits) for `N` districts | **`₹2.20L–₹2.50L/dist/yr`** *(ex-GST) vs **`₹1.68L/dist/yr`** direct cost at 30-dist scale* | **~24–33% gross margin** *(funds R&D & buffer)* | Y1–Y3+ |
| **R3. State Integration Fee (One-Time)** | State Transport / Health IT | Authorized NIC `eDAR`, `ERSS 112`, NHA `TMS 2.0`, `ABDM` adapters + SSO + `STQC` security sign-off | **`₹8L–₹18L` per state** *(one-time milestone-billed)* | ~40% service margin | Y1–Y3 |
| **R4. Enterprise / Insurer / Highway CSR Modules (Optional, Non-PII)** | NHAI Concessionaires / Mining Fleets / CSR Foundations | Anonymised black-spot corridor delay audits & ambulance-coverage gap maps (`F-16 NAADI-108` — zero personal/PHI data!) | **`₹3L–₹10L/corridor/yr`** | ~65–75% software margin | Y2–Y3 |
| **R5. Ecosystem Hardware Add-On (`F-18`, Optional)** | State Disaster / Forest Dept | `BIPAD-MESH` 865 MHz LoRa solar mileposts for zero-cellular ghat/forest stretches (outsourced BOM + AMC) | **Pass-through BOM + 15% AMC** *(separate Phase-2 tender)* | Low-capex partner model | Y2–Y5 |
| **R6. Non-Dilutive Grants** | SISFS, MeitY Startup Hub, CoERS, Philanthropy | De-risking R&D, Odia dialect ASR corpus (`M-02`), independent IIT BBS evaluation | **`₹10L–₹50L`** cumulative | Non-dilutive | Y0–Y2 |

> **Pricing Honesty Check:** At **`₹2.25L/dist/yr`**, a 30-district Odisha contract totals **`₹67.5L/yr`** — still only **`0.141%`** of EMAS Phase-II (`₹479.69 Cr/yr`), **`2.6` Odisha `108` ambulances** (`₹25.93L` each), and **`0.74 lives/yr`** break-even at the conservative 2018 fatality baseline (`₹91.16L`). Public buyers pay sustainable vendor margin *without* risking insolvency or cutting corners on STQC/24×7 uptime!

*(Strict ethical red line: **Zero** patient lead-generation commissions, **zero** hospital referral kickbacks, **zero** insurer bidding on victim triage! Routing `ETDC` stays 100% deterministic, clinical-capability-based, and auditable.)*

---

## 3. Competitive Moat (Warren Buffett + Peter Thiel Lenses)

| Moat Layer | How It Works | Why Copycats / Big IT Vendors Stall |
|---|---|---|
| **1. Cross-Agency Seam (Thiel 0→1)** | Sits *precisely* at the orphaned seam between **3 departments** (`Transport/112` + `Health/108/GJAY` + `Home/Police eDAR`). No single ministry's legacy vendor owns all three. | Typical tenders build vertical silos (e.g., *only* `108` GPS or *only* hospital billing). |
| **2. Ground-Truth Reliability Ledger (Buffett Flywheel)** | Every dispatch + `ACK` + paramedic `verify-dropoff` (`E-06`) compounds district-level CT-uptime and turn-away truth — impossible to buy or scrape. | More trips → better freshness calibration (`exp(-λΔt)`) → fewer traps → stronger NHM/SHAS dependency. |
| **3. Zero-Hardware / Existing-Desk Cost Floor** | Plugs into paid `Arogya Mitra` desks and citizens' existing 2G phones (`₹1.68L/dist/yr` direct cost). | Hardware-heavy startups (`LoRa`, `CCTV`, smart beacons) carry vandalism/capex drag 10×–50× higher. |
| **4. Pre-Built Regulatory Safe Harbour** | Engineered around `CDSCO` Jul 2026 non-MDSW boundary, `DPDP s.7(f)` emergency basis, `s.134A` anonymity, and Dec 2026 transfer-ban SOP. | Generic ML/AI apps face 12–24 month SaMD licensing or biometric-gate rollbacks. |
| **5. High-Trust Low-Switching Openness** | Open `FHIR R4` + Apache 2.0 `DIGIPIN` + zero-PII `RS2` protocol removes *fear of vendor lock-in* for IAS officers while making our *operations & SLA* the sticky layer. | Paradoxically, open standards **accelerate** B2G adoption over closed proprietary SaaS. |

---

## 4. India Stack & Fintech Hooks (Zero Speculative Crypto!)

- **`PM-RAHAT` Cashless Claims Velocity (`TMS 2.0`):** Pre-filled drafts (`F-08`) + `T-6h` police `eDAR` nudges (`F-09`) cut claim rejections caused by missed `24h/48h` authentication windows — **improving cash-flow predictability for empanelled private GJAY hospitals** (turning compliance into their financial ally!).
- **`Rah-Veer` PFMS Disbursement Integrity (`₹25,000`):** Anti-hijack `SHA-256` Commit-Reveal (`F-04`) + `msisdn_hmac` `5/yr` cap (`E-05`) cuts treasury leakage on **PFMS/Aadhaar** payouts under MoRTH's Good Samaritan fund.
- **`ABDM` / `ABHA` + `HFR`:** `Temp-UUID → ABHA` (`F-07`) seamlessly links anonymous Golden-Hour trauma admissions to India's digital health ledger once identity is known.
- **`MVAF` (Motor Vehicle Accident Fund):** Clean `eDAR` + `FHIR R4` evidentiary linkage streamlines lawful statutory reimbursement without burdening grieving families.
- **No Transaction Fee:** `RAHAT-SETU` takes **0%** cut of `PM-RAHAT` (`₹1.5L`) or `Rah-Veer` (`₹25k`) payouts. Revenue is purely flat transparent B2G SaaS/O&M.
