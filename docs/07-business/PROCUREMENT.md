# PROCUREMENT — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [BUSINESS_MODEL](BUSINESS_MODEL.md) · [GTM](GTM.md) · [FINANCIALS](FINANCIALS.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md) · [INFRASTRUCTURE](../05-ops/INFRASTRUCTURE.md)

> **Purpose:** Map the exact government buying, legal, hosting, and anti-lock-in path for **Odisha** (and pan-India replication) under **GFR 2017**, **GeM**, **NHM/SHAS**, and **Commerce & Transport Dept** procurement norms. *(Threshold rules below reflect standard GFR 2017 / GeM framework — verify Odisha Finance Dept's latest `OGFR` delegation limits and any 2026 GFR amendments with dept procurement officer before filing!)*

---

## 1. Active Odisha Government Buyer Map

| Department / Body | Key Role / Named Office *(Verified Dec 2026)* | Budget Line / Scheme | What They Authorize |
|---|---|---|---|
| **Commerce & Transport Dept, Govt. of Odisha** | **Shri N.B.S. Rajput, IAS (1999)** — Principal Secretary *(appointed 5 Feb 2026, retaining CMD OSRTC; succeeding Smt. Usha Padhee, IAS, now ACS H&UD / Chair IDCO)* | State Road Safety Fund / **Odisha–IIT Madras MoU (23 Dec 2024)** | Pilot sanction, DRSC directives, `Rakshak` link, policy ownership |
| **NHM Odisha / SHAS Odisha** *(Health & Family Welfare Dept)* | Mission Director NHM / CEO SHAS *(confirm incumbent during Jan 2027 briefing)* | **`108` EMRI / EMAS Phase-II** (`₹479.69 Cr/yr`) & **`GJAY`/`PM-RAHAT`** IT line | `108` CAD integration, `Arogya Mitra` desk SOP, monthly `CT:DOWN` audit |
| **Odisha Police (`SCRB` / `eDAR` Cell)** | ADG/IG (`SCRB`) & SPs of **Sundargarh** + **Khordha** | State Police Modernization / `CCTNS`–`eDAR` | `24h/48h eDAR` SI onboarding (`F-09`), `Bipad Bandhu` (`F-17`) |
| **Odisha Computer Application Centre (`OCAC`)** | State Designated Agency (IT vetting / hosting) | State Data Centre / `MeghRaj` cloud empanelment | Security vetting, `NIC MeghRaj` deployment review, SSO |

---

## 2. Three-Step Procurement Path (Zero Cold-Tender Trap!)

```mermaid
flowchart LR
    S1["Stage 1: Pilot (₹3.56L–₹8L)<br/>CSR Grant (MCL) / CoERS MoU<br/>or GFR Rule 149/155 Small Pilot<br/>(Sundargarh + Khordha, 90 days)"] --> S2["Stage 2: State Proof & Empanelment<br/>Independent IIT BBS Audit<br/>STQC Security Cert + OCAC Review<br/>DPIIT Startup Exemption (GeM)"]
    S2 --> S3["Stage 3: 30-Dist Rollout (₹50.45L–₹67.5L/yr)<br/>GeM Custom Bid / OCAC RFP<br/>Annual SaaS + O&M SLA Contract<br/>(3-yr extendable, zero lock-in)"]
```

### Stage 1 — 90-Day Pilot (`Days 1–90`: `₹3.56L`–`₹8.00L`)
- **Recommended Fastest Route:** **CSR-funded / Institutional MoU Pilot** (e.g., **MCL** under Companies Act s.135 Schedule VII + **Odisha–IIT Madras 23 Dec 2024 MoU**) — zero L1 price-war delay, moves in 4–8 weeks.
- **Alternative Govt Direct Route (`GFR 2017`):** Under **GFR 2017** (and equivalent `OGFR` rules), small-value pilots under `₹5L` (check exact current revised `Rule 154`/`155` monetary ceilings — MoF updated certain GFR thresholds in 2024–2025!) can run via **Local Purchase Committee / Limited Tender** or **DPIIT-recognised Startup Innovation/PoC Procurement** (relaxed prior-turnover & prior-experience norms per **DPIIT OM** / **GFR Rule 173(i)**).

### Stage 2 — Tender Readiness & `GeM` Onboarding (`Months 4–6`)
- **Incorporation & Exemptions:** Incorporate Pvt Ltd / LLP + obtain **DPIIT Startup Recognition** (`Startup India`) + **Udyam MSME** registration → unlocks **EMD exemption**, **prior-turnover / experience relaxation** on **GeM** and state tenders (mandatory check: public safety/STQC security standards are *never* exempted!).
- **GeM Listing (`gem.gov.in`):** Register as verified service provider under *Cloud-Based SaaS / Emergency Response Dispatch Software Support & Managed Services* (or **Custom Bid for Services** when NIC `eDAR` / `FHIR R4` interoperability specs are written into tender BoQ).
- **Security Clearance Before Go-Live:** Complete **`STQC`-empanelled CERT-In auditor VAPT** (`₹3L` already budgeted in state cost line 5!) + `OCAC` architecture sign-off.

### Stage 3 — 30-District Odisha Contract (`₹67.5L/yr` Ex-GST SLA; `₹50.45L/yr` Direct Cost)
- **Contract Structure:** Fixed **per-district annual managed-service SLA** (no variable per-victim fee, no hidden API surcharges — fair cap on SMS/IVR fair-use bursts!).
- **Evaluation Model:** Request **QCBS (e.g., 70% Technical / 30% Financial)** under **GFR Rule 192** rather than pure L1, since life-safety uptime (`99.5%`), `STQC` compliance, `non-MDSW` safety, and `eDAR` fidelity directly affect public safety.
- **Milestone Payments (Cash-Flow Safe):** `30%` onboarding/DLT/district verification · `30%` live go-live & desk training sign-off · `40%` quarterly SLA compliance (uptime, `ACK` latency, monthly `CT:DOWN` audit PDF).

---

## 3. Data Localization, Cloud Residency & Security Compliance Checklist

| Requirement | Regulatory Basis | How `RAHAT-SETU` Complies in Production |
|---|---|---|
| **100% India Data Residency** | `DPDP Act 2023` + `MeitY` Govt Cloud Policy + `OCAC` norms | **Primary:** **NIC `MeghRaj`** (`GI Cloud`) or **MeitY-empanelled CSP** — e.g., **AWS Mumbai `ap-south-1`** (`EC2`, `RDS PG`, `S3 Object Lock`). Zero cross-border backups or overseas LLM/ASR APIs! |
| **Immutable Audit Retention (180 Days)** | `CERT-In` Directions (28 Apr 2022) + **6h incident reporting** | `E-04` `audit_events` SHA-256 chain mirrored daily to WORM `S3 Object Lock` (`ap-south-1`, `180d+`), NTP-synced (`IST`/`UTC` via NIC NTP). |
| **Encryption & Key Custody** | `DPDP Rules 2025` Rule 6 *(activating 13 May 2027)* + `ISO 27001` | TLS 1.3 in transit, AES-256 at rest; **`K_srv` pepper & `K_vel` HMAC key** held in **HSM/KMS** (state-owned key option if hosted on NIC `MeghRaj`). |
| **Zero-PII / `s.134A` Compliance** | `MV Act s.134A` + `DPDP s.7(f)` | `commit_hash` excluded from `FHIR`; `Temp-UUID` replaces biometric gate checks; `msisdn_hmac` irreversible without caller `Reveal`. |
| **Medical Device Carve-Out** | `CDSCO/MD/GD/MDSW/01/2026` (21 Jul 2026) | Tender Scope & Intended Use explicitly locks *non-diagnostic logistics/coordination only* — zero SaMD regulatory block. |
| **Telecom & `TRAI DLT`** | `TRAI TCCCPR 2018` | State or vendor registers **Principal Entity (`PE`, `₹5,900` incl. GST)** with transactional/service-implicit headers (`108`/`112` govt exemption route optional). |

---

## 4. Open-Standards Anti-Lock-In Clause (For IAS Procurement Officers!)

Every B2G contract ships with a **4-point State Sovereignty Guarantee** — removing the #1 fear of senior bureaucrats signing SaaS contracts:
1. **100% Data Ownership:** All `E-01..E-10` records belong exclusively to Govt. of Odisha; nightly export in **open PostgreSQL dump + NRCeS `FHIR R4` JSON + CSV**.
2. **Permissive Core Dependencies:** Apache 2.0 `DIGIPIN`, MIT FastAPI/React, BSD MapLibre/OSRM — zero proprietary geocoding or closed map licences.
3. **Open Wire Spec:** `RS2` `<160B` GSM-7 spec and `api/openapi.yaml` (OpenAPI 3.1) allow *any* state SI (`OCAC`/`NIC`) to maintain or replace adapters after contract expiry.
4. **90-Day Transition Assistance:** Clean handover runbook + `DNS`/DLT header transfer clause upon termination — zero ransom risk.
