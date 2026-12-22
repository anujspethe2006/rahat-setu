# GLOSSARY — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](../01-product/PRD.md) · [ARCHITECTURE](../03-engineering/ARCHITECTURE.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Indian Road-Safety, Health & Governance Acronyms

| Term / Acronym | Full Form / Meaning | Context in `RAHAT-SETU v2.1` |
|---|---|---|
| **`108` / EMRI** | Odisha's free public Emergency Medical Response ambulance service (`866` core ambulances; `428` replaced for `₹111 Cr` = `₹25.93L`/veh) | Primary transport consumer of `ETDC` routing (`F-05`); governed by the **10 Dec 2026 SOP** banning `108` secondary transfers |
| **`112` / ERSS** | Emergency Response Support System (India's unified emergency helpline) | Future national ingress target (`Android ELS` `<50m` GPS + `sms:112` URI) |
| **`14555` / CGRMS** | Central Grievance Redressal Management System (`AB-PMJAY` / `SHAS` helpline) | Escalation destination for logged hospital gate turn-aways (`R-07`, `F-10`) |
| **`ABDM` / `ABHA`** | Ayushman Bharat Digital Mission / Ayushman Bharat Health Account | Deferred victim linking via `Temp-UUID → ABHA` (`F-07`) — zero biometric gate delay |
| **`AIS-140` / `AIS-230`** | Automotive Industry Standards: `AIS-140` (mandatory commercial/mining GPS); `AIS-230` (V2V C-V2X draft: vol. Oct 2027 / mand. Oct 2028) | Contextual road-safety standards (note: `AIS-140` powers Theme 01 `SEEMA-GATI`, not MVP `RAHAT-SETU`) |
| **`Arogya Mitra` (`PMAM`)** | Pradhan Mantri Arogya Mitra — existing mandated **24×7 help-desk clerk** at `AB-PMJAY`/`GJAY` hospitals | `P-04` persona; owns 1-tap `ACK` (`F-06`) and pre-filled `TMS 2.0` draft — zero added ER-nurse clicks |
| **`Bhashini`** | India's National Language Translation Mission (`Dhruva` API; `IndicConformer` Odia `or` ASR) | Optional online-only speech enrichment (`M-02`, `F-13`) with mandatory 4-tap fallback (`R-06`) |
| **`Bipad Bandhu`** | Odisha Police Southern Range's community road-safety/emergency volunteer cohort (`₹2,000`/cert) | Phase-2 volunteer alert ring target (`F-17`), *not* in 92h MVP |
| **`CDSCO MDSW`** | Central Drugs Standard Control Organisation — Medical Device Software guidance (`CDSCO/MD/GD/MDSW/01/2026`, **21 Jul 2026**, 62p) | Carves non-diagnostic logistics/EHR/admin software **outside MDR 2017** licensing (`R-05`) |
| **`CERT-In`** | Indian Computer Emergency Response Team | Mandates **6-hour** breach reporting & **180-day** log retention (`F-14`, `E-04`) |
| **`CHC`** | Community Health Centre (block-level public facility, typically lacking 24×7 CT) | Exemplified by `CHC Lahunipara` — a **transfer trap** under the Dec 2026 SOP |
| **`CoERS`** | Centre of Excellence for Road Safety, **IIT Madras** (paired with **RBG Labs**) | Hackathon organiser & technical partner (`23 Dec 2024` Odisha–IITM MoU) |
| **`DEC`** | District Evaluation Committee (reviews `Rah-Veer` claims + `eDAR` verification) | Required human corroboration against collusive staged crashes (`R-04`) |
| **`DIGIPIN`** | Digital Postal Index Number (India Post + IIT-H + ISRO NRSC; Apache 2.0; `4m×4m` alphanumeric grid) | Exact geocoding (`F-02`); Dak Bhawan vector `39J-49L-L8T4`, Lahunipara `2M2-KC6-K2TM` |
| **`DLT`** | Distributed Ledger Technology (`TRAI TCCCPR 2018` telecom SMS registration; PE `₹5,900` incl. GST) | Mandatory production anti-spam gate for transactional Indian SMS (`F-01`) |
| **`DPDP`** | Digital Personal Data Protection Act 2023 & Rules 2025 (**13 Nov 2025**; Ph2 `13 Nov 2026` Consent Mgrs; Ph3 **`13 May 2027`** core Fiduciary rules) | **`s.7(f)`** authorizes emergency medical processing without prior consent |
| **`DRSC`** | District Road Safety Committee | Weekly/monthly district oversight body reviewing `CT:DOWN` & pilot audits |
| **`eDAR`** | Electronic Detailed Accident Report (MoRTH / NIC statutory crash-reporting portal, evolved from `iRAD`) | Linked via `E-07` `edar_packets`, pre-filled export (`F-08`), and **`24h/48h` police auth clock** (`F-09`) |
| **`EMAS Ph-II`** | Odisha Emergency Medical Ambulance Services Phase-II (`₹2,398.45 Cr / 5 yr` = **`₹479.69 Cr/yr`**) | Benchmark denominator: 30-dist `RAHAT-SETU` = **`0.105%`** |
| **`FHIR R4`** | Fast Healthcare Interoperability Resources Release 4 (`4.0.1`), profiled by **NRCeS** for `ABDM` | Open interoperable JSON handoff bundle (`F-08`, `API-09`) |
| **`GeM` / `GFR 2017`** | Government e-Marketplace / General Financial Rules 2017 | Public procurement rails for post-pilot Odisha rollout (`PROCUREMENT.md`) |
| **`GJAY`** | Gopabandhu Jan Arogya Yojana (Odisha's state health assurance scheme aligned with `AB-PMJAY`; `~789–790` private hospitals) | Private hospitals opened strictly to RTA victims by **10 Dec 2026 `108` SOP** |
| **`HFR`** | Health Facility Registry (under `ABDM`) | Standard identifier mapped into `FHIR R4 Organization.identifier` |
| **`iRAD`** | Integrated Road Accident Database (predecessor to `eDAR`, developed with IIT Madras/NIC) | Foundational crash database extended by `RAHAT-SETU`'s post-crash SLA layer |
| **`MCL`** | Mahanadi Coalfields Limited (Title Partner, PanIIT Odisha Summit 2027) | Heavy mining-tipper corridor CSR pilot sponsor target (`NH-143` Sundargarh) |
| **`MoRTH`** | Ministry of Road Transport and Highways (Govt. of India) | Publisher of *Road Accidents in India 2025* (mid-Dec 2026) & `PM-RAHAT` / `Rah-Veer` |
| **`MV Act s.134A` / `s.162`** | Motor Vehicles Act: **`s.134A`** = Good Samaritan protection; **`s.162`** = cashless Golden-Hour treatment mandate | Legal pillars protecting bystander anonymity & funding `PM-RAHAT` |
| **`MVAF`** | Motor Vehicle Accident Fund | Statutory pool funding cashless Golden-Hour RTA reimbursement under `PM-RAHAT` |
| **`NIC MeghRaj`** | National Informatics Centre GI Cloud | Govt-preferred India-resident hosting alternative to AWS `ap-south-1` |
| **`NHM` / `SHAS`** | National Health Mission / State Health Assurance Society (Odisha) | Core health operators of `108` EMRI, `GJAY`, and `Arogya Mitra` desks |
| **`PFMS`** | Public Financial Management System | Aadhaar-linked bank disbursement rail for `₹25,000 Rah-Veer` rewards |
| **`PM-RAHAT`** | Cashless RTA Treatment Scheme (**13 Feb 2026**, `S.O. 2015(E)`, `2489(E)`, `952(E)`) — **`₹1.5L / 7 days`** across all road categories; biometric gate check rolled back | Requires police `eDAR` auth within **`24h` (non-life-threat)** / **`48h` (life-threat)** (`F-09`) |
| **`Project Rakshak`** | Odisha road-safety first-responder training program (`GIZ + IRCS + ASDC`; `30,000` volunteer target) | Primary pre-enrolled cohort for `<50 KB` Field PWA (`F-03`) & Phase-2 `F-17` |
| **`Rah-Veer`** | MoRTH Good Samaritan Scheme (**21 Apr 2025**): **`₹25,000`** payout (up from `₹5,000`), max **`5×/yr`** | Protected by Commit-Reveal (`F-04`) + `msisdn_hmac` `5/yr` cap (`E-05`) |
| **`RATH`** | CoERS / IIT Madras road-safety framework/initiative *(listed alongside `5E`, `eDAR`, `Sanjaya` — verify verbatim expansion on `coers.iitm.ac.in` before final PDF)* | Cited IIT Madras research lineage — `RAHAT-SETU` feeds post-crash ground truth upstream |
| **`RTA` / `MLC`** | Road Traffic Accident / Medico-Legal Case | Determines `108` Dec 2026 GJAY eligibility & police `eDAR` linkage |
| **`Sanjaya`** | CoERS / IIT Madras geospatial road-safety analytics platform | Downstream analytics consumer of `RAHAT-SETU` `CT:DOWN` & `eDAR` timestamps |
| **`SISFS`** | Startup India Seed Fund Scheme | Non-dilutive PoC grant target (`FINANCIALS.md`) |
| **`STQC`** | Standardisation Testing and Quality Certification (MeitY) | Security certification budgeted (`₹3L`) in 30-district state ops line |
| **`TAEI`** | Tamil Nadu Accident and Emergency Care Initiative | Proven state trauma registry referenced in CoERS positioning; Odisha has no `TAEI` |
| **`TARA`** | CoERS / IIT Madras trauma-care/emergency-response framework *(listed alongside `iRAD`/`TAEI` — verify verbatim expansion on `coers.iitm.ac.in` before final PDF)* | Referenced in v2.1 competitive positioning (alongside `TAEI` and `iRAD`) |
| **`TMS 2.0`** | Transaction Management System 2.0 (NHA claims platform for `AB-PMJAY` / `PM-RAHAT`) | Target schema for pre-filled `Arogya Mitra` intake drafts (`F-08`, `E-07`) |

---

## 2. `RAHAT-SETU` Domain & Technical Terms

| Term | Meaning |
|---|---|
| **`BIPAD-MESH` (`F-18`)** | Phase-2 concept for `865 MHz` solar LoRa mileposts in zero-cellular forest/ghat dead zones (Koraput/Koida); **out of MVP scope** |
| **Commit-Reveal (`F-04`)** | Two-phase crypto protocol: caller publishes `H = SHA-256(...)` pre-arrival (`COMMIT`), proves preimage (`PIN_6` or `salt_64b`) once at ER desk (`REVEAL`) to stop SMS/clerk hijack |
| **`CT:DOWN`** | Status code logged when a hospital declines or lacks working CT (`R-03`, `E-06`); feeds monthly NHM GJAY audit |
| **`ETDC` (`F-05`, `M-01`)** | **Estimated Time to Definitive Care** = `T_drive + T_queue + T_2nd_xfer + T_admin` (deterministic, non-ML, auditable) |
| **GSM-7 ASCII (`RS2`)** | Standard 7-bit SMS encoding capped at `<160B` single segment; frames: `CR` (`80B`), `2G-TXT` (`38B`), `RV-SMS` (`32B`), `AK` (`65B`), `SL` (`62B`) |
| **`K_srv` (Server Pepper)** | Secret HSM/KMS key prepended inside production `Mode A` `SHA-256(K_srv \|\| ...)` so 6-digit PINs cannot be brute-forced offline |
| **`MIST` Flags (`M-03`)** | Caller-reported **non-diagnostic** logistical descriptors: `M` (mechanism, e.g. `M2` = 2W high-energy), `H` (`H0` = no helmet), `B` (`B1` = visible bleed), `U` (`U1` = unresponsive) |
| **`msisdn_hmac`** | Keyed `HMAC(K_vel, MSISDN)` stored on `E-01`/`E-05` to enforce `5/yr` `Rah-Veer` caps without exposing plaintext phone numbers |
| **`NAADI-108` (`F-16`)** | Absorbed Phase-2 module for black-spot / mining-shift `108` ambulance pre-positioning |
| **Non-MDSW Boundary** | Strict design lock keeping `RAHAT-SETU` outside `CDSCO/MD/GD/MDSW/01/2026` medical-device licensing (logistics/admin only — zero diagnosis!) |
| **`Rule 02` (Honest Reporting)** | CoERS rule requiring teams to publish accuracy *and* failure modes honestly (stale pings, dead zones, ASR WER, monsoon slowdowns, refusals, fraud) |
| **`SIMULATED_SEED`** | Mandatory label on seeded live-hospital fields (bed counts, CT queue minutes, timing constants) in MVP so judges never confuse seed data with live telemetry (`R-09`) |
| **`Temp-UUID → ABHA`** | Zero-biometric temporary case token issued at arrival (`F-07`) allowing immediate cashless stabilisation before identity linking |
| **Transfer-Ban Guardrail** | Hard `ETDC` penalty (`+45m` private ambulance wait + onward drive) reflecting Odisha's **10 Dec 2026 `108` SOP** prohibiting secondary transfers of stable patients |
| **`TTL` (4h Heartbeat Decay)** | Freshness timer on `API-05` hospital shift pulses; stale `>4h` entries decay via `exp(-λΔt)` and trigger a 10s voice check (`R-01`) |
