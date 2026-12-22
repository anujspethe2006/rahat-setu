# COMPLIANCE — RAHAT-SETU v2.1 (India & Global Regulatory Matrix)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Legal / Compliance Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PRIVACY](PRIVACY.md) · [MEDICAL_DEVICE](MEDICAL_DEVICE.md) · [SECURITY_ARCHITECTURE](SECURITY_ARCHITECTURE.md) · [RISK_REGISTER](RISK_REGISTER.md) · [SLA](../05-ops/SLA.md)

> **Disclaimer:** Regulatory status verified via web search as of **23 December 2026**. Treat this matrix as engineering compliance guidance; obtain formal state Solicitor General / legal counsel sign-off prior to live Odisha production deployment.

---

## 1. India Horizontal Laws & Directives

| Law / Regulation | Applies? | What It Requires | How We Comply in MVP (Hackathon) | What's Needed for Production (v1/v2) | Owner |
|---|---|---|---|---|---|
| **DPDP Act, 2023 & DPDP Rules, 2025** *(Ph1 13 Nov 2025; Ph2 Consent Mgrs 13 Nov 2026; **Ph3 Rules 6–7: 13 May 2027**)* | **Yes** | Notice, security safeguards (`Rule 6`), 72h breach notice (`Rule 7`), rights, children's data (`s.9`), **`s.7(f)` emergency legitimate use** | Zero scene PII, `msisdn_hmac`, draft Odia/EN notice, `Temp-UUID`, synthetic seed only | Formal DPO, DPBI breach workflow, Consent Manager seam for non-emergency opt-ins, final Odia legal notice review pre-**13 May 2027** | Rishabh |
| **IT Act, 2000** (`s.43A` legacy, `s.66`, `s.70B(6)`, `s.79`) | **Yes** | Reasonable security practices; cybercrime prohibitions; CERT-In directions compliance | TLS design, RBAC, hash-chained logs, zero unauthorised govt portal access | Maintain ISO 27001 / STQC-equivalent controls; legal terms classifying operator role | Rishabh |
| **IT (Intermediary Guidelines) Amendment Rules, 2026** *(notified 10 Feb 2026 — SGI / Deepfakes)* | **Indirect / Low** | Labelling & provenance metadata for Synthetically Generated Info (SGI); 3h/2h takedown | Not a public social/UGC platform; zero generative image/video/audio output | Keep `M-02` ASR non-generative; if v2 adds public media or AI summary, watermark/label outputs + grievance officer | Rishabh |
| **CERT-In Directions (28 Apr 2022)** | **Yes** | **6h** cyber-incident reporting; **180d** rolling logs **in India**; **NIC/NPL NTP** clock sync | Structured UTC/IST JSON logs, `F-14` hash chain verifier, written 6h playbook | AWS `ap-south-1` S3 Object Lock (`180d`), Chrony NTP drift monitor `<50 ms`, designated CERT-In POC | Rishabh |
| **MeitY India AI Governance Guidelines** *(5 Nov 2025)* | **Partially** *(voluntary)* | 7 Sutras (Trust, People First, Fairness, Accountability, Explainability, Safety); IndiaAI Safety Institute alignment | `M-01` deterministic/auditable; `M-02` optional w/ honest noisy-WER disclosure & 4-tap fallback | Quarterly dialect/noise WER audit across Odisha districts (`Koraput`, `Sundargarh`, `Khordha`) | Suraj |
| **Aadhaar Act, 2016** *(post-Puttaswamy s.57 limits)* | **No (Avoided!)** | Restricts private mandatory Aadhaar e-KYC; requires AUA/KUA licence | **Zero Aadhaar collected or stored** at crash scene or intake (`F-07`) | Any `Rah-Veer` / `ABHA` KYC handled strictly by licensed govt **PFMS / DigiLocker / ABDM** rails | Rishabh |
| **TRAI TCCCPR (DLT Commercial SMS)** | **Yes (v1)** | Mandatory **Principal Entity (`PE`) registration (`₹5,900` incl. GST)**, approved headers & templates | Local SMS webhook simulator (`API-02`), exact ASCII GSM-7 frames (`80/38/32/65/62 B`) | Register PE on Jio/Airtel/Vi DLT (valid per portal terms), approve `RHSETU` transactional header & templates | Rishabh |
| **Telecom Act, 2023** | **Indirect** | Governs telecom networks, spam/interception, caller-ID integrity | Uses licensed telecom aggregator (Exotel), zero raw PSTN/GSM interception | Verify aggregator licence/VNO compliance & lawful-interception carve-out in MSA | Rishabh |
| **RPwD Act, 2016 & GIGW 3.0** | **Yes (Govt UI)** | Accessible public digital services (contrast, screen reader, keyboard, Indic scripts) | High-contrast 4-icon PWA, Odia/EN, WCAG-aligned tokens | Formal GIGW 3.0 & **WCAG 2.2 AA** third-party accessibility audit prior to state portal embed | Anuj |
| **Consumer Protection Act, 2019 & Dark Patterns Rules, 2023** | **Low** | No deceptive UX / hidden fees (free citizen emergency service) | Zero ads, zero fees, clear 1-tap `ACCEPT`/`DECLINE` actions | Keep voluntary `Rah-Veer` claim flow free of coercive defaults | Anuj |
| **Copyright / Patents (`s.3(k)`) / Trade Marks Acts** | **Yes** | Clean OSS licences; `s.3(k)` bars software *"per se"* patent; TM clearance for `"RAHAT-SETU"` | Apache 2.0 `DIGIPIN`, MIT/BSD-3 stack, synthetic datasets | Run IP India Class 9/42/44 trademark search before public branding; keep clean OSS attribution | Rishabh |
| **GeM / GFR 2017 / State Localisation** | **Yes (B2G)** | Public procurement rules, Startup India relaxations, India data residency | Transparent bottom-up costing (`₹3.56L`/`₹50.45L`), OSS zero lock-in | DPIIT Startup recognition, GeM vendor onboarding, NIC MeghRaj/OCAC hosting clause | Rishabh |

---

## 2. India Sector-Specific Laws (Transport, Health & Geospatial)

| Law / Policy | Applies? | What It Requires | How We Comply in MVP | What's Needed for Production | Owner |
|---|---|---|---|---|---|
| **MV Act, 1988 — `s.134A`** *(Good Samaritan Protection)* | **Yes** | Legal immunity from civil/criminal liability & mandatory anonymity for crash helpers | Zero name/Aadhaar at scene; `commit_hash` decoy; bystander ref excluded from `FHIR` | Train PS & hospital staff; add helpline banner if unlawful summoning occurs | Rishabh |
| **MV Act, 1988 — `s.162 / s.164B` & `PM-RAHAT` Scheme** *(launched 13 Feb 2026)* | **Yes** | `₹1.5L / 7d` cashless RTA care; `24h` non-life-threat / `48h` life-threat stabilization; `eDAR + TMS 2.0 + ERSS-112` | Live `24h/48h` SLA timers (`F-09`), zero-biometric arrival (`F-07`), `eDAR`/`TMS 2.0` schema draft (`F-08`) | Formal MOU with **MoRTH/NIC (`eDAR`)** & **NHA (`TMS 2.0`)** for authorized API writes | Rishabh |
| **`Rah-Veer` Scheme** *(effective 21 Apr 2025)* | **Yes** | `₹25,000` reward/incident (equal split if multiple), **5/yr cap/person**, PFMS DBT, 10 national awards (`₹1L`) | Commit-Reveal `F-04`, `msisdn_hmac` `5/yr` cap, 3-party quorum design | State DEC workflow + PFMS DBT integration (external partner handles KYC/bank account) | Rishabh |
| **Odisha `108` SOP** *(10 Dec 2026)* | **Yes** | Opens ~789 GJAY private hospitals strictly to RTA victims; **prohibits `108` secondary transfer** of stable patients | Hard capability gate & `T_2nd_xfer` penalty in `M-01`/`F-05` router avoids CT-less traps | Sync live SHAS/GJAY empanelment feed; monthly `CT:DOWN`/gate-refusal report | Suraj |
| **MDR-2017 & `CDSCO/MD/GD/MDSW/01/2026`** *(issued 21 Jul 2026)* | **Excluded (Verified!)** | Medical purpose software = Class A–D MDSW; **admin/logistics/EHR excluded** | Deterministic logistics routing only; CI `mdsw-copy-guard` (`R-05`); CycloneDX SBOM generated | Maintain intended-use boundary; **re-review legally before adding any diagnostic ML!** *(See [MEDICAL_DEVICE.md](MEDICAL_DEVICE.md))* | Rishabh |
| **ABDM Health Data Management Policy & NRCeS `FHIR R4`** | **Yes (v1)** | Consent-driven `ABHA` linking, HFR facility IDs, interoperable `FHIR R4` profiles | Schema-validated `FHIR R4` JSON export (`API-09`), `Temp-UUID → ABHA` placeholder | ABDM Sandbox certification (M1/M2/M3) + HFR/HPR sync + production approval | Rishabh |
| **Clinical Establishments Act & State Trauma Norms** | **Indirect** | Emergency stabilization obligation of hospitals | Supports compliance via pre-arrival notice & paramedic turn-away log (`F-10`) | Align hospital MOU terms with Odisha CDMO/SHAS | Rishabh |
| **Geospatial Data Guidelines, 2021** | **Yes (Low Risk)** | Liberalised civilian mapping in India; avoid restricted defence/border mapping | Uses Apache 2.0 `DIGIPIN` + public OSM/Indian road graphs (standard `lat/lon`) | Exclude any restricted defence installation polygons if ever deploying near border cantts | Suraj |

---

## 3. Global Regulations (Only If Expanding Beyond India — e.g., BIMSTEC / Global)

| Regulation | Applies in Odisha? | Positioning & Notes |
|---|---|---|
| **GDPR / UK GDPR** | **No** (India residents/hosts only) | Privacy-by-design (`DPDP s.7(f)` ≈ GDPR Art. 6(1)(d) vital interests) enables low-friction EU port |
| **EU AI Act** | **No** | Core `M-01` is non-AI deterministic math; note emergency dispatch AI *could* trigger Annex III high-risk scrutiny in EU if autonomous — kept strictly human-in-the-loop |
| **HIPAA (US) / FDA SaMD** | **No** | Non-US; non-diagnostic logistics positioning mirrors FDA CDS non-device exclusion |

---

## 4. Licences, Partner Rails & Certifications Roadmap

- **Licences held by partners (we do NOT duplicate):** Telecom carrier/VNO (**Exotel** / DLT operator), payment/DBT (**PFMS** / State Treasury), health ID/claim (**NHA `TMS 2.0` / ABDM**), police FIR/MLC (**NIC `eDAR` / CCTNS**), `108` ambulance licence (**EMRI / SHAS Odisha**).
- **Licences we obtain directly (v1):** **TRAI DLT Principal Entity (`₹5,900`)**, DPIIT Startup India certificate, GeM seller profile.

| Certification / Audit | Target Stage | Estimated Cost / Note |
|---|---|---|
| **Baseline API/PWA VAPT** | Pre-Pilot (Day 0–30) | `₹25,000` (included in pilot budget) |
| **STQC / CERT-In Empaneled Security Audit** | Pre-State Go-Live (Day 90–180) | `₹3,00,000` (included in state budget) |
| **WCAG 2.2 AA / GIGW 3.0 Accessibility Audit** | State Portal Embed (Month 6) | Part of state rollout QA |
| **ISO/IEC 27001 (ISMS)** | Year 1–2 (Multi-State Scale) | Enables national NIC/MoRTH tenders |
| **SOC 2 Type II** | Year 2 (If global/CSR enterprise SaaS) | Optional; ISO 27001 prioritized for India B2G |
| **ISO/IEC 42001 (AIMS)** | Only if ML/LLM enters critical path | Not required while `M-01` stays deterministic |
