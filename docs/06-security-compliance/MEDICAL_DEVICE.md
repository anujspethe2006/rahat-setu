# MEDICAL_DEVICE — RAHAT-SETU v2.1 (`CDSCO/MD/GD/MDSW/01/2026` Boundary Analysis)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Regulatory Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [COMPLIANCE](COMPLIANCE.md) · [RISK_REGISTER](RISK_REGISTER.md) · [SECURITY_ARCHITECTURE](SECURITY_ARCHITECTURE.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)

---

## 1. Executive Conclusion (TL;DR)

> **Determination:** **RAHAT-SETU v2.1 (MVP & v1) is 100% NON-MDSW (outside the licensing scope of India's Medical Devices Rules, 2017)** based on the Central Drugs Standard Control Organization's final **Guidance Document on Medical Device Software (`CDSCO/MD/GD/MDSW/01/2026`, 62 pages, issued 21 July 2026)** under the **Drugs and Cosmetics Act, 1940**.
>
> It performs **emergency facility-capability logistics, messaging, and administrative workflow routing only** — **never** diagnosis, prediction, clinical triage, or treatment recommendation.

---

## 2. Regulatory Basis (`CDSCO/MD/GD/MDSW/01/2026`, Issued 21 Jul 2026)

1. **Legal Status:** Issued by CDSCO Medical Devices Division following the October 2025 public draft. Section 2.0 clarifies it is an **interpretive operational guide** (not a new statute) explaining how existing **MDR-2017** rules apply to software.
2. **Unified Terminology:** Consolidates prior *SaMD* (Software as a Medical Device) and *SiMD* (Software in a Medical Device) drafts under one overarching term: **Medical Device Software (MDSW)** — covering standalone software, mobile/cloud apps, embedded device software, AI/ML tools, and IVD software.
3. **Core Qualification Test (Intended Medical Purpose):** Software qualifies as MDSW **only if** the manufacturer intends it for a medical purpose: *diagnosis, prevention, monitoring, prediction, prognosis, treatment, or alleviation of a disease, injury, or disability*.
4. **Explicit Exclusions:** **Administrative hospital systems, EHR storage, scheduling/billing software, logistics/dispatch registries, and general wellness apps** making no medical or diagnostic claim sit **outside MDR-2017**.
5. **Risk Classes (if in-scope):** Four classes (**Class A** low → **Class D** high) evaluated by *(significance of information: inform / drive / treat)* × *(healthcare situation: non-serious / serious / critical)*.

---

## 3. Component-by-Component Non-MDSW Qualification Audit

| Component / Model ID | What It Actually Does | Outputs | Medical Purpose Test? | Classification Verdict |
|---|---|---|---|---|
| **2G Trigger / `DIGIPIN` (`F-01`, `F-02`, `F-03`)** | Encodes caller-reported location (`2M2-KC6-K2TM`) and discrete bystander checkboxes (`M2`, `H0`, `B1`, `U1`) into `<160 B` ASCII SMS | Structured location + admin dispatch packet | **No** — communications & location encoding | **OUT OF SCOPE (Non-MDSW)** |
| **`M-01` Deterministic `ETDC` Router (`F-05`)** | Sums `T_drive + T_queue + T_2nd_xfer + T_admin` and filters hospitals possessing static/pulsed facility flags (`has_CT_24x7`, `trauma_team`, `gjay_empanelled`) | Ranked hospital facility list + skip reason (`NO_CT`) | **No** — administrative/logistical facility matching (*equivalent to ambulance CAD dispatch*) | **OUT OF SCOPE (Non-MDSW)** |
| **`M-02` Optional Bhashini Odia ASR (`F-13`)** | Speech-to-text transcription of Odia call into plain text; always human-confirmed or overridden by 4-tap icons | Text transcript (ephemeral) | **No** — general language transcription | **OUT OF SCOPE (Non-MDSW)** |
| **`M-03` Optional Rule-Based MIST Normalizer** | Regex/keyword mapper converting confirmed caller words (`"head"`, `"bleeding"`, `"unconscious"`) into non-diagnostic `M/H/B/U` logistics tags | Pre-selected tag flags pending confirmation | **No** — administrative form pre-fill; zero inference beyond user statement | **OUT OF SCOPE (Non-MDSW)** |
| **`Arogya Mitra` Desk & `eDAR`/`TMS 2.0`/`FHIR` (`F-06..F-09`)** | Bed/CT readiness ACK, `24h/48h` statutory police clock countdown, JSON export, `Temp-UUID → ABHA` intake | Administrative workflow & interoperability records | **No** — explicitly excluded EHR/admin workflow | **OUT OF SCOPE (Non-MDSW)** |
| **Commit-Reveal `Rah-Veer` (`F-04`) & Audit (`F-14`)** | `SHA-256` receipt integrity & `CERT-In` 180d log chain | Cryptographic hashes | **No** — reward anti-fraud & security logging | **OUT OF SCOPE (Non-MDSW)** |

**IMDRF / CDSCO Significance Check:** Even though road trauma is a *"critical"* situation, `RAHAT-SETU` provides **facility logistics & communication** (where is an open CT scanner?) — it does **NOT** *"diagnose,"* *"drive clinical management,"* or *"treat/diagnose a patient condition."* That keeps it cleanly **outside** the Class A–D matrix — *provided* we strictly guard our intended-use statement and product copy (`R-05`)!

---

## 4. Forbidden vs Permitted Product Language (`R-05` Anti-Scope-Creep Guardrail)

This table governs **README, UI copy, Pitch Deck, Demo Video, API specs, and press notes**. Enforced automatically in CI by **`mdsw-copy-guard`** in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)!

| ❌ FORBIDDEN (Could Trigger MDSW Re-Classification!) | ✅ PERMITTED (Accurate Logistics-Only Wording) |
|---|---|
| *"AI diagnoses TBI / intracranial bleed"* | *"Caller-reported 2W/head-impact logistics flag (`M2/H0`)"* |
| *"Predicts patient mortality / survival score"* | *"Estimates Time-to-Definitive-Care (`ETDC` minutes) facility routing delta"* |
| *"Clinical triage engine / autonomous medical triage"* | *"Capability-gated trauma-hospital dispatch router (avoids CT-less facilities)"* |
| *"Recommends / prescribes emergency treatment"* | *"Sends pre-arrival facility notice to standby ER team"* |
| *"CDSCO-approved medical device"* *(False & unlawful claim!)* | *"Non-MDSW logistics software (outside `CDSCO/MD/GD/MDSW/01/2026` scope)"* |
| *"Replaces ER doctor / paramedic judgement"* | *"Decision-support logistics wire; all clinical care remains with licensed clinicians"* |

### Technical Enforcement
- `API-12` (`GET /v2/health`) explicitly returns `"mdsw_boundary": "logistics_only"`.
- HTTP responses include header `X-MDSW-Boundary: logistics_only` (locked feature flag `FF_STRICT_NON_MDSW_HEADER=true`).
- Pre-arrival ER view (`P-05`) displays a persistent disclaimer strip: *"Non-diagnostic logistics notice — verify clinically on arrival."*

---

## 5. Triggers That WOULD Cross Into CDSCO MDSW Scope (Do NOT Ship Without Licence!)

If any future roadmap version (`v3+`) proposes adding **any** of the following, **STOP release** and initiate formal regulatory classification first:

| Hypothetical Future Feature | Likely CDSCO Class | Why It Crosses the Line |
|---|---|---|
| Camera/photo **bleed-volume / pupil / GCS estimator** | **Class B or C** | Generates diagnostic/severity info for a serious/critical condition |
| Automated **TBI / internal-bleeding ML risk score** from vitals/telemetry | **Class C** | Drives urgent clinical management in a critical condition |
| Direct **ambulance ventilator / ECG / defibrillator integration** displaying alarms | **Class B / C** | Monitoring/physiological parameter interpretation (or inherits parent device class) |
| Autonomous **dispatch withholding care** (*"do not send ambulance"*) | **Class C / D** | High-impact clinical/triage exclusion decision |

---

## 6. Compliance Pathway *If* Future Versions Cross Into MDSW

Should `v3+` deliberately pursue a clinical MDSW module, it must follow the full **CDSCO/MD/GD/MDSW/01/2026** pipeline:
1. **Quality & Risk Standards:** Implement **ISO 13485** (QMS), **IEC 62304** (medical software lifecycle), and **ISO 14971** (risk management).
2. **AI/ML Technical File (if ML):** Indian-cohort training/validation/test datasets, demographic bias testing, explainability, and post-market drift monitoring (aligned with ICMR 2023 ethical guidelines + CDSCO 2026 AI section).
3. **Test Licence / Clinical Investigation:** Apply via **National Single Window System (`NSWS`)**.
4. **Commercial Manufacturing Licence:** Class A/B via **State Licensing Authority**; Class C/D (and all imports) via **Central Licensing Authority / CDSCO** on **`cdscomdonline.gov.in`**.
5. **Cybersecurity & SBOM:** Formal vulnerability management + **CycloneDX SBOM** + post-market surveillance plan.

---

## 7. Proactive Best-Practice Hygiene Adopted *Today* (Even as Non-MDSW)

Even though `RAHAT-SETU v2.1` is **non-MDSW**, we voluntarily adopt the **two modern pillars** emphasized in `CDSCO/MD/GD/MDSW/01/2026`:
- **Automated CycloneDX SBOM:** Generated on every commit/PR/weekly scan via `aquasecurity/trivy-action` in [`.github/workflows/security.yml`](../../.github/workflows/security.yml) and archived alongside releases.
- **Lifecycle Cybersecurity & Auditability:** `OWASP Top 10:2025` controls, `CERT-In` 180-day logs, hash-chained `audit_events` (`F-14`), and planned `STQC` audit — ensuring effortless due diligence for hospitals, SHAS, and state health secretaries.
