# COMPETITIVE_ANALYSIS — Landscape, Positioning & Moat (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](PRD.md) · [BUSINESS_MODEL](../07-business/BUSINESS_MODEL.md) · [PITCH](../00-overview/PITCH.md)

> **Source Integrity Note:** Funding, city counts, and G-Cloud pricing below reflect publicly verified sources checked **22–23 Dec 2026** (exact URLs in footnotes/sources). Where commercial per-trip rates vary by city/tier, verified ranges are stated without guessing exact private contracts.

---

## 1. Competitor & Baseline Ecosystem Table (8 Comparators)

| System | Region / Backing | Verified Funding / Cost | Core Capabilities | Key Weaknesses vs Odisha Dec 2026 Reality |
|---|---|---|---|---|
| **1. `108` / EMAS Odisha** *(Ziqitza / EMRI GHS)* | Odisha public PPP (866 core fleet; 428 replaced) | **₹111 Cr** fleet replacement (`₹25.93L`/veh); EMAS Ph-II **₹2,398.45 Cr / 5 yr** (`₹479.69 Cr/yr`) | Toll-free `108` voice CAD; BLS/ALS/boat fleet across 30 districts; Dec 10 SOP covers ~789–790 GJAY private hospitals | Voice-heavy verbal landmarks; static nearest-clinic routing; **no live CT/ICU ACK gate**; **prohibited from secondary transfers** (Dec 10 SOP); no `Rah-Veer` crypto or `eDAR` SLA clock |
| **2. `TAEI` + CoERS `iRAD`/`TARA`** *(TN Govt + IIT Madras)* | Tamil Nadu & pan-India MoRTH | Govt/NHM funded (public infrastructure; free to citizens) | Standardized trauma hospital registries (`TAEI`), multi-dept crash DB (`iRAD`), police field reporting (`TARA`), `eDAR` backbone | **Upstream/downstream anchor — NOT a competing product!** Built primarily for *post-incident reporting/registry & TN tertiary network*; lacks 2G bystander commit-reveal, real-time `PMAM` `90s` ACK cascade, Odisha Dec 10 transfer-ban guardrail, and `24h/48h PM-RAHAT` SLA nudges |
| **3. `RED.Health`** *(ex-StanPlus)* | India private (metros + Tier-1/2 + air/train network) | **~$38M+** raised (`$20M` Series A Jan 2022 + `$20M` Series B May 2024 led by Jungle Ventures) | Aggregated/managed BLS/ALS/air fleet; hospital & corporate B2B contracts; subscription plans (transparent urban pricing) | **Commercial urban payer model** (paid corporate/patient transport); negligible coverage in rural mining corridors like NH-143 Sundargarh; smartphone/app centric; no `PM-RAHAT` `24h/48h eDAR` or `Rah-Veer` integration |
| **4. `Medulance`** | India private (500–600 cities; 15,000+ fleet; Delhi PPP) | **₹24 Cr** Series A-2 + earlier **`$3M`** Series A; Sub plans **₹899–1,099/yr** (indiv.), **₹1,099–1,399/yr** (family); per-trip market BLS ~₹1k–3.5k / ALS ~₹3k–8k+ | Connected 5G ambulance dispatch; B2C subscriptions; B2B corporate & hospital partnerships; PPP fleet management | **Paid/urban-centric** aggregator (5G focus doesn't match 2G NH-143 dead zones); no Odisha Dec 10 transfer-ban routing, no `Arogya Mitra` 1-tap `TMS 2.0` draft, no anti-hijack `Rah-Veer` receipt |
| **5. `GoodSAM`** | UK / Global (NHS trusts, police, major trauma) | Free to responders; UK G-Cloud: **£45,000/yr** cardiac alerting + **£25,000/yr** kit registry + **£10,000/yr** app-less CPR video + £4–£12/user/mo dispatch/skills | Alerting trained nearby responders; CAD integration; app-less live video for 999 callers | **Assumes dense trained responder pool & 4G/LTE** (rural Odisha NH-143 has sparse density & patchy 2G); high FX-equivalent public licensing (~₹45–90L+/yr per single service); zero Indian DPI (`DIGIPIN`, `FHIR R4` NRCeS, `eDAR`, `PM-RAHAT`, `Rah-Veer`) |
| **6. `RAAH Connect`** | India academic/prototype (IRE Journals) | Unfunded prototype / research | Kotlin Android patient + driver apps, React dispatcher dashboard, Firebase cascade dispatch | **Smartphone-app-only** (fails 2G keypad cold-start test); cloud Firebase dependency (no offline `sms:` or `DIGIPIN`); no capability/CT gating, zero `PM-RAHAT`/`eDAR`/`Rah-Veer`, no `CDSCO` non-MDSW boundary |
| **7. `SmartEVP+`** | India open-source / student IoT (GitHub) | Unfunded prototype (ESP32/RPi HW per junction) | AI voice triage agent + BLS/ALS dispatch + IoT edge traffic-light green preemption | **Wrong bottleneck for rural Odisha** (mining highways lack smart signalized junctions); requires roadside IoT capex + maintenance; AI voice triage risks `CDSCO` MDSW creep; no hospital CT gate, `eDAR`, or `Rah-Veer` |
| **8. Generic SMS / Crash-SOS Apps** *(~80% hackathon baseline)* | Hackathon repos / Play Store SOS | Free / negligible | Phone accelerometer → Google Maps "nearest hospital" pin + SMS alert | **Lethally wrong in Odisha 2026:** sends unconscious 2W victim to nearest **no-CT CHC**, triggering Dec 10 transfer trap; uncached app cold-start fails first-time 2G bystanders; bearer SMS leaks `Rah-Veer` claims; ignores `24h/48h eDAR` |
| **`RAHAT-SETU v2.1` (Ours)** | Odisha beachhead → India DPI / BIMSTEC | **`₹3.56L/yr`** (1-dist pilot) · **`₹50.45L/yr`** (**30 dists = `₹1.68L/d/yr`**) | Dual 2G IVR/SMS (`<160B`) + `<50 KB` PWA · `DIGIPIN` · Capability-gated `ETDC` · Existing `PMAM` `90s/180s` ACK · Zero-biometric `Temp-UUID` · `FHIR R4`/`eDAR`/`TMS 2.0` · `24h/48h` SI SLA · `SHA-256` Commit-Reveal `Rah-Veer` · Non-MDSW (`CDSCO Jul 2026`) | *Honest limits (`Rule 02`):* depends on hospital pulse freshness (`R-01`), zero-bar forest gaps until Phase-2 LoRa (`R-02`), cannot physically force open a locked gate (`R-07`), mocks govt APIs in MVP |

*(Positioning note on `TAEI` + `iRAD`/`TARA`: **Complementary, not antagonistic!** `RAHAT-SETU` is explicitly designed as the **low-bandwidth real-time pre-hospital trigger + hospital-ACK + SLA bridge** feeding cleanly into `iRAD`/`eDAR`/`TAEI`-style state registries.)*

---

## 2. Positioning Map (Mermaid Quadrant / Strategic Grid)

*Note: Rendered as a structured flowchart map because standard Mermaid `quadrantChart` is outside the supported rendering subset.*

```mermaid
flowchart LR
    subgraph Q1["High Rural 2G Readiness + Policy/DPI Integration"]
        RS["RAHAT-SETU v2.1<br/>(2G + CT Gate + eDAR SLA + Rah-Veer)"]
    end
    subgraph Q2["Low Rural 2G Readiness + High Policy/DPI Integration"]
        TAEI["TAEI + iRAD / TARA<br/>(Strong TN Registry & Police Reporting)"]
    end
    subgraph Q3["High Rural Reach + Low Hospital-Cap/SLA Integration"]
        S108["108 / EMAS Static CAD<br/>(Fleet exists; blind routing)"]
    end
    subgraph Q4["Low Rural 2G Readiness + Commercial/Urban or Proto"]
        RED["RED.Health / Medulance<br/>(Paid Urban Fleets)"]
        GS["GoodSAM<br/>(UK Responder Ring, £45k/yr+)"]
        RAAH["RAAH Connect / SmartEVP+<br/>(App / Signal IoT Protos)"]
        GEN["Generic SMS SOS Apps<br/>(Nearest-Clinic Trap)"]
    end
    S108 -->|"Add ETDC + PMAM ACK + SLA"| RS
    TAEI -.->|"Upstream feed into"| RS
    GEN -->|"No CT Gate, Cold-Start Fail"| S108
```

---

## 3. Our Moat (Thiel 0→1 Wedge & Switching-Cost Defensibility)

1. **Regulatory & SOP Fit (Timing Secret):** Built *around* three live 2025–2026 Indian rules that commercial apps ignore — Odisha's **10 Dec 2026 `108` transfer-ban SOP**, **`PM-RAHAT` biometric rollback + `24h/48h eDAR` clock**, and **`CDSCO/MD/GD/MDSW/01/2026` non-MDSW boundary**.
2. **Zero-Capex Structural Cost Advantage:** Piggybacks on **already-funded public assets** (`866` `108` ambulances, `24×7 Arogya Mitra` desks, `30k Rakshak` volunteers, `DIGIPIN`, `FHIR R4`) — yielding **`₹1.68L/district/yr`** statewide vs **£45,000/yr+** (`GoodSAM` cardiac-only) or `₹25.93L` for a single ambulance.
3. **Closed-Loop Hospital Trust Data (`E-02`/`E-06`):** Every verified drop-off (`CT worked?`, `Turned away?`) and `CT:DOWN` decline builds a living, tamper-evident **district trauma reliability ledger** (`E-04`) that static Google Maps/hospital directories do not possess.
4. **Crypto-Protected Citizen Trust (`F-04`):** `SHA-256` Commit-Reveal resolves the statutory contradiction between **`MV Act s.134A`** anonymity and **`₹25k Rah-Veer`** Aadhaar/PFMS verification — unlocking Good Samaritan reporting without building a surveillance app.

### Why Competitors Cannot Copy Fast
- **Private Aggregators (`RED.Health`, `Medulance`):** Their VC unit economics rely on urban/corporate paid transport, not free rural `108` government trauma routing — cannibalizing their core margin would misalign with investors.
- **`GoodSAM`:** Priced and engineered for dense UK/EU 4G responder ecosystems; lacks Indian statutory rails (`eDAR`, `TMS 2.0`, `GJAY`, `DIGIPIN`, Odia 2G IVR, `s.134A`/`Rah-Veer`).
- **Hackathon Clones:** Adding `SHA-256` Commit-Reveal, `CDSCO` non-MDSW auditability, zero-new-nurse `Arogya Mitra` UX, `DIGIPIN`, and `FHIR R4` ↔ `eDAR` ↔ `TMS 2.0` schema mapping is straightforward individually, yet **integrating all 5 with live Odisha policy buy-in (CoERS + Transport Dept + SHAS + Police)** creates institutional inertia and trust that generic apps cannot replicate overnight.

---

## 4. Verification Sources
- `RED.Health` funding (`$20M` Series A Jan 2022, `$20M` Series B May 2024 Jungle Ventures): VCCircle, Tracxn, Healthcare Radius, Forbes India (checked Dec 2026).
- `Medulance` funding (`₹24 Cr` Series A-2 + `$3M` Series A), city coverage (500–600), subscription plans (`₹899–1,399/yr`): Dealroom, PTINews, Medulance.com (checked Dec 2026).
- `GoodSAM` UK G-Cloud pricing (`£45,000/yr` cardiac, `£25,000/yr` kit registry, `£10,000/yr` CPR video): `service.gov.uk` G-Cloud listing (checked Dec 2026).
- `TAEI`, `iRAD`, `TARA`, CoERS IIT Madras: `iitm.ac.in`, `nitiforstates.gov.in`, `pib.gov.in`, `taei.co.in` (checked Dec 2026).
- `SmartEVP+` & `RAAH Connect`: GitHub (`SmartEVP+`), `irejournals.com` (`RAAH Connect`) (checked Dec 2026).
- Odisha `108` SOP (10 Dec 2026), `PM-RAHAT`, `Rah-Veer`, `DIGIPIN`, `CDSCO Jul 2026`: [biblehackathon.md](../../../biblehackathon.md) & [PROJECT_BRIEF.md](../00-overview/PROJECT_BRIEF.md).
