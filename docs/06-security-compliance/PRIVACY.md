# PRIVACY — RAHAT-SETU v2.1 (`DPDP Act 2023` & `DPDP Rules 2025`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Data Protection Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [COMPLIANCE](COMPLIANCE.md) · [SECURITY_ARCHITECTURE](SECURITY_ARCHITECTURE.md) · [THREAT_MODEL](THREAT_MODEL.md) · [MEDICAL_DEVICE](MEDICAL_DEVICE.md) · [OBSERVABILITY](../05-ops/OBSERVABILITY.md)

---

## 1. Statutory Context & Phased Timeline (Verified December 2026)

Under the **Digital Personal Data Protection Act, 2023** and **DPDP Rules, 2025** (notified **13 Nov 2025**, `G.S.R. 843(E)`):

| Phase | Effective Date | Provisions | Status on 23 Dec 2026 |
|---|---|---|---|
| **Phase 1** | **13 Nov 2025** | Definitions, rule-making powers, constitution of **Data Protection Board of India (DPBI)** | **IN FORCE** |
| **Phase 2** | **13 Nov 2026** | **Consent Manager framework** (`Rule 4`, `s.6(9)`, `s.27(1)(d)`) | **IN FORCE** (integration seam ready) |
| **Phase 3** | **13 May 2027** | **Core Data Fiduciary obligations:** Notice (`Rule 3`), Consent, **Reasonable Security Safeguards (`Rule 6`)**, **72h Breach Reporting (`Rule 7`)**, Children's Data (`s.9`), Data Principal Rights (`ss.11–14`), Erasure & Penalties | **TARGET COMPLIANCE DATE (<5 months away!) — Designed & enforced from Day 1** |

### Legal Basis: `DPDP Act s.7(f)` Medical Emergency + Zero Scene PII
- **Crash Victim Emergency Logistics (`P-02`):** Processed **without waiting for itemized consent** under **`s.7(f)` Legitimate Use** — *"responding to a medical emergency involving a threat to the life or immediate threat to the health of the Data Principal or any other individual."*
- **Bystander (`P-01`):** **Zero scene PII!** No name, no Aadhaar, no face photo, no address collected at the roadside. Only an irreversible peppered **`commit_hash`** (`H`) and keyed **`msisdn_hmac`** (`5/yr` cap) persist for emergency dedupe and voluntary later `Rah-Veer` reward claim (`MV Act s.134A`). Optional callback/PFMS claim requires **fresh post-incident explicit consent**!
- **Operational Users (`P-03..P-06`):** Processed under `s.7(a)`/`s.7(i)` (State/employment function) and explicit institutional onboarding notice.

---

## 2. Personal Data Inventory (Mapped to `E-01..E-10`)

| Entity / Field | Personal Data? | Purpose | Legal Basis (`DPDP 2023`) | Retention | Who Sees It |
|---|---|---|---|---|---|
| **`E-01` `commit_hash`** | Pseudonymous | Tamper-proof `Rah-Veer` claim link | `s.7(f)` emergency + `s.7(a)` voluntary payout | 30 d (unclaimed) / 7 yr (paid statutory record) | System, DEC auditor |
| **`E-01` `msisdn_hmac`** | Pseudonymous (keyed HMAC) | Enforce `5/yr` `Rah-Veer` cap & SMS dedupe | `s.7(f)` + anti-fraud public interest | Rolling **15 months** (covers FY audit), then crypto-shred | System only (never displayed!) |
| **`E-01` `geo_point`, `digipin`** | Indirect (if linked) | Dispatch ambulance & `eDAR` site pin | `s.7(f)` emergency + `MV Act` | Operational 90 d; anonymized hotspot aggregate retained | `108`, assigned hosp, assigned PS SI |
| **`E-01` `triage_flags`** (`M/H/B/U`) | Health-adjacent (**non-diagnostic**) | Capability-gated routing (`CT` / `trauma_team`) | `s.7(f)` emergency | 90 d active; 7 yr medico-legal (`eDAR`) | Assigned `108`, PMAM, ER physician |
| **`E-01` Raw `PIN_6` / Raw `MSISDN`** | **NOT STORED** | Computed transiently in gateway RAM (`R-11`) | N/A (**discarded immediately**) | **0 s** (never persisted to DB/logs!) | Nobody |
| **`E-02` `hospitals` (facility metadata)** | No (institutional) | Routing & freshness pulse | Public interest / SHAS registry | Live + history 2 yr | Authorized dispatch/ops; coarse public view |
| **`E-03` `dispatch_offers`** | No direct PII | ACK SLA (`90s`/`180s`) & audit | `s.7(f)` + SLA governance | 1 yr ops / 7 yr dispute | `108`, target hospital, SHAS |
| **`E-04` `audit_events`** (`actor_role`, hashes) | Pseudonymous staff ref | Tamper-evident `CERT-In` trail (`F-14`) | Legal obligation (`IT Act s.70B(6)`) | **180 d min** WORM (`7 yr` `eDAR`) | Security auditor, CERT-In on demand |
| **`E-05` `rahveer_claims`** | Pseudonymous (PFMS handled externally) | Verify 3-party quorum & `5/yr` cap | Voluntary consent (post-rescue) + `Rah-Veer` | 7 yr financial audit (GFR) | DEC, Transport Dept; **excluded from `FHIR`!** |
| **`E-06` `paramedic_verifications`** | No victim PII | `CT:DOWN` / gate-refusal audit (`F-10`) | Public-health oversight | 3 yr SHAS audit | SHAS/NHM GJAY Audit Cell |
| **`E-07` `edar_packets`** (`Temp-UUID → ABHA`) | **Yes (sensitive victim link)** | `PM-RAHAT` ₹1.5L/7d & police `eDAR` | `s.7(f)` + `MV Act s.162` | **7 yr** statutory medico-legal (or state archive law) | Assigned hospital + assigned PS SI + NHA/NIC |
| **`E-08` `sms_deliveries`** (metadata only) | Pseudonymous msg ID | DLR verification, DLT billing (`R-08`) | Legitimate operational + TRAI audit | **180 d** (`CERT-In` / TRAI) | Ops SRE only (body **never** holds raw PIN!) |
| **`E-09` `users_roles`** (`auth_subject`, `org_id`) | Yes (staff work identity) | RBAC/ABAC authentication | Employment / institutional onboarding | Active + 180 d post-offboard | Admin / Security lead |
| **`E-10` `sim_runs`** | **No** (100% synthetic!) | Monte Carlo benchmark (`F-12`) | N/A | Indefinite (research reproducibility) | Public / Judges |
| **Optional `M-02` Voice Audio** | Yes (voice biometric risk) | Optional Odia ASR transcript | Explicit opt-in prompt | **0 s** (dropped in RAM after `M-03` tag extract) | Ephemeral Bhashini session only |

---

## 3. Consent Flows & Bilingual Notice Text (`Rule 3`, Ready for 13 May 2027)

### A. Emergency Trigger (`s.7(f)` — No Blocking Consent Pop-Up!)
During an active crash, blocking screens kill people. The Field PWA (`F-03`) displays a **1-line non-blocking privacy strip** and Odia IVR plays a 3-second preamble:
- **English:** *"Emergency Notice: Location and crash-type flags go only to 108, the ready hospital & police (`DPDP s.7(f)`). No name or Aadhaar is required (`MV Act s.134A`). To claim a voluntary `Rah-Veer` reward later, save your 6-digit PIN."*
- **Odia (Draft — Native review pending by `Team Savyasachi / Odisha Health`, due pre-pilot):** *"ଜରୁରୀକାଳୀନ ସୂଚନା: କେବଳ ସ୍ଥାନ ଓ ଦୁର୍ଘଟଣା ତଥ୍ୟ ୧୦୮, ଡାକ୍ତରଖାନା ଓ ପୋଲିସକୁ ଯିବ । କୌଣସି ନାମ ବା ଆଧାର ଆବଶ୍ୟକ ନାହିଁ ।"*

### B. Post-Rescue Voluntary `Rah-Veer` Reward Consent (`s.6` Opt-In)
Only **after** victim drop-off and if the bystander chooses to claim **`₹25,000`**, they visit the DEC/state portal or tap `Claim`, seeing an itemized bilingual notice specifying: exact fields shared with Transport Dept/PFMS, purpose (`Rah-Veer` DBT payout), withdrawal link, and Grievance Officer contact. *Declining consent never deletes their `s.134A` protection!*

### C. Family Care-Location SMS (`F-15`)
Triggered **only** when a bystander/family member voluntarily provides a relative's phone number at scene or ER desk, transmitting hospital name & landmark only — **zero clinical diagnosis or injury photos**.

### D. Consent Manager Readiness (`DPDP Rules 2025` Phase 2 — In Force 13 Nov 2026)
For non-emergency secondary uses (e.g., voluntary anonymized research follow-up or longitudinal `ABDM` health-record linking), v1 integrates via **DPBI-registered Consent Managers / ABDM Consent Manager** (`s.6(9)`). Emergency dispatch itself **never** gates on Consent Manager availability!

---

## 4. Children's Data Handling (`DPDP s.9`)

- **Real-world reality:** Pedestrians & 2W pillion passengers include minors (`<18`).
- **Legal rule:** `DPDP s.9` normally requires verifiable parental consent and bans tracking/behavioural profiling of children. **Exception:** `DPDP Rules 2025` (Fourth Schedule) & **`s.7(f)`** permit **strictly necessary processing to respond to a medical emergency / protect health** without prior verifiable parental consent.
- **Hard commitments:** **Zero** advertising, **zero** behavioural tracking, **zero** profiling, and **zero** public display of minor crash victims. Parental/guardian notice is delivered once the child is stabilized via hospital `Arogya Mitra` / family desk.

---

## 5. Data Principal Rights & Grievance Redressal (`ss.11–14`)

| Right | How Honoured | SLA |
|---|---|---|
| **Right to Access Summary** | Authenticated portal request (or hospital desk for victims via Temp-UUID/ABHA) | `≤ 15 days` |
| **Right to Correction / Update** | `Arogya Mitra` / PS SI updates `E-07` link with audit trail (`E-04` keeps prior hash) | `≤ 7 days` |
| **Right to Erasure** | Non-statutory records (optional callbacks, expired un-claimed commits) erased/crypto-shredded; *statutory medico-legal `eDAR`/PFMS records retained strictly per law (`s.12(3)`)* | `≤ 30 days` |
| **Right to Grievance Redressal** | Designated **Data Protection & Grievance Officer** (Pilot: `Team Savyasachi` Nodal; Prod: **State Transport / SHAS DPO**) | Ack `≤ 48 h`, resolve `≤ 30 days` (escalates to **DPBI** if unresolved) |
| **Right to Nominate** | Supported for family/next-of-kin of incapacitated/deceased crash victims (`s.14`) | Upon verified hospital/legal proof |

---

## 6. DPIA (Data Protection Impact Assessment) Summary

Although pilot volume sits below any *Significant Data Fiduciary (`SDF`)* designation, state-wide deployment (`30 districts`, health-adjacent + police data) warrants a **voluntary DPIA** (`Rule 13` best practice):
- **Primary Privacy Risks:** (1) Re-identification of anonymous bystander via cell-tower/SMS logs (`R-11`); (2) Unauthorised cross-hospital peeking at trauma patients; (3) Function creep into traffic surveillance or insurance denial.
- **Key Mitigations:** `Mode A` PIN stripping + `Mode B` client-side salt, `msisdn_hmac` keyed pseudonymization, **excluded helper ref in `FHIR R4`**, strict ABAC by `hospital_id`/`ps_code`, prohibited biometric gate checks (honours `PM-RAHAT` biometric rollback!), and annual STQC + privacy audit.

---

## 7. Cross-Border Transfer & Data Localisation

- **Policy:** **Zero cross-border personal data transfers.**
- All compute, DB (`RDS PG 16`), backups, logs (`S3 WORM`), and DR replicas (`ap-south-1` Mumbai + `ap-south-2` Hyderabad) stay **100% inside the territorial borders of India**.
- **Optional external tools:** GitHub CI runs strictly on **synthetic seed fixtures** (`SIMULATED_SEED`), zero production PII ever enters GitHub Actions, SaaS error trackers, or foreign LLM APIs.

---

## 8. Privacy by Design Checklist

- [x] Data minimization: zero name, zero Aadhaar, zero selfie at scene.
- [x] Zero biometric admission (`F-07`, `Temp-UUID → ABHA`).
- [x] Helper identity decoupled from clinical `FHIR R4` bundle (`API-09`).
- [x] Purpose limitation: logistics routing only — zero insurance scoring, zero ad tech.
- [x] Automatic log redaction (`pii-log-guard` CI check + `OBSERVABILITY §2`).
- [x] Ephemeral audio handling for optional `M-02` Bhashini ASR.
