# RESPONSIBLE_AI — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi (Rishabh Shah — Compliance/Crypto, Suraj Saggam — AI/Sim)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [MODELS](MODELS.md) · [AI_EVALS](AI_EVALS.md) · [PRIVACY](../06-security-compliance/PRIVACY.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Core Commitment: Zero Diagnostic Autonomy & Assistive Logistics Only

**RAHAT-SETU v2.1 never diagnoses a patient, predicts clinical prognosis, refuses care to anyone, or autonomously overrides a paramedic or doctor.** Every automated component (`M-01`, `M-02`, `M-03`) operates strictly in **non-diagnostic pre-hospital logistics and administrative handoff**, honoring:
- **`CDSCO/MD/GD/MDSW/01/2026` (21 Jul 2026)** — stays outside Medical Device Software (MDR 2017) licensing,
- **MV Act s.134A (Good Samaritan protection)** — zero compulsory scene Aadhaar/identity for helpers,
- **Odisha `PM-RAHAT` biometric rollback** — zero biometric/facial gate checks blocking crash admission (`F-07`), and
- **DPDP Act / Rules** — purpose limitation, minimization (`p24` hash, Temp-UUID), and India data residency (`ap-south-1` / NIC MeghRaj).

---

## 2. Autonomy Levels & Human-in-the-Loop (HITL) Control Points

| Decision / Step | Component | Autonomy Level | Human Owner | Override / Appeal Path |
|---|---|---|---|---|
| **Crash flag entry** | `M-02` ASR (opt.) + `M-03` Rules | **L0 — Pre-fill Assist** | `P-01` Bystander / `Rakshak` / `108` caller | Mandatory **4-tap icon confirm (`<6 s`)**; ASR never dispatches unconfirmed |
| **Hospital ranking & transfer-ban skip** | `M-01` `ETDC` Scorer | **L1 — Decision Support** | `P-03` `108` EMRI Paramedic / CAD | 1-tap paramedic override to Backup #2 (`reason_code` logged, no punishment!) |
| **Hospital readiness acceptance** | `F-06` Offer Timer | **L1 — Escalation Timer** | `P-04` `Arogya Mitra` (PMAM) | Manual `ACCEPT`/`DECLINE` (`CT:DOWN`, `ICU:0`); auto-cascades on timeout |
| **Drop-off truth & gate refusal** | `F-10` Verification | **L0 — Human Input** | `P-03` Paramedic | 2s modal triggers instant reroute + SHAS/CGRMS `14555` review (human committee!) |
| **Clinical ER assessment & CT order** | None (Human only) | **Zero AI** | `P-05` ER Trauma Physician | Complete clinical sovereignty; `M/H/B/U` is a non-diagnostic heads-up only |
| **`eDAR` police authentication (`24h/48h`)** | `F-09` SLA Clock | **L0 — Workflow Nudge** | `P-06` Police Station SI | SI verifies scene & approves; system only counts down & sends `T-6h` reminder |
| **`Rah-Veer` `₹25,000` reward approval** | `F-04` Commit-Reveal | **L1 — Integrity Proof** | District Evaluation Committee (DEC) + Police | Reveal proves *hash match*, **NOT payout entitlement**; locked/capped cases go to human DEC |

---

## 3. Bias, Fairness & Equity Analysis (Odisha Context)

| Dimension | Potential Disparity Risk | How RAHAT-SETU Mitigates It | Residual Limitation (`Rule 02`) |
|---|---|---|---|
| **Rural / Mining-Belt vs Urban** | NH-143/Sundargarh has fewer CT hospitals & patchier 4G than Bhubaneswar/Khordha | Zero-app **2G missed-call / Odia IVR / `38 B` ASCII SMS** (`F-01`); bypasses CT-less rural CHCs only for severe flags, preserving CHC care for minor crashes | Zero-bar forest/ghat dead zones (`R-02`) still need Phase-2 `BIPAD-MESH` (`F-18`) |
| **Tribal & Minority Dialects** | Sundargarh/interior Odisha includes Sambalpuri, Kui, Santali, Mundari speakers underserved by standard Odia ASR (`M-02`) | **4-tap visual universal icons** (`<6 s`, bike/helmet/drop/person) require zero reading or standard-Odia fluency; Bhashini is strictly optional | Non-Odia IVR voice prompts need Phase-2 tribal-language packs with ITDA/district partners |
| **Low-Literacy & Feature-Phone Users** | Smartphone-only apps systematically exclude older, poorer, and rural keypad bystanders (`P-01`) | Missed-call + 3-key IVR + `sms:` URI (`<50 KB` PWA optional only for repeat `Rakshak` volunteers) | Requires printed toll/dhaba signage with easy toll-free number (`v1` rollout) |
| **Road-User Vulnerability (2W / Pedestrians)** | `48.1%` of Odisha 2025 fatalities are 2W riders; `20.4%` India are pedestrians | Flag model (`M1`/`M2`/`H0`) explicitly surfaces vulnerable-road-user crashes for rapid CT-ready routing | No bias-inducing demographic scoring (age, caste, income, vehicle cost NEVER enter `M-01`!) |
| **Gender & Fear of Harassment / Summons** | Women & marginalized bystanders hesitate to give phone numbers/ID at night crashes | **Zero Aadhaar / zero name at scene**; MV Act s.134A reassurance on IVR/receipt; `MSISDN` stored only as `msisdn_hmac` (`DPDP`) | Social hesitancy persists beyond tech; mitigated by community `Rakshak` awareness |
| **Private vs Public Hospital Equity** | Algorithm could over-route solely to paying private sites or solely overload public hubs | `M-01` is **ownership-neutral** (`GOVT`, `GJAY_PVT`, `TRUST` scored identically by `ETDC` + live `ACK` + `CT`) — zero commercial steering! | Public RGH-class queues remain higher unless NHM expands CT staffing |
| **Caste / Religion / Identity Neutrality** | Potential downstream profiling in victim admission | **Zero caste, religion, name, photo, or biometric** enters `M-01`, `M-02`, or `M-03` (`Temp-UUID → ABHA` deferred post-stabilization!) | Post-admission identity handled strictly inside authorized `PM-RAHAT` / `eDAR` |

---

## 4. Explainability & Contestability

1. **Single-Line Human Explanation (`M-01`):** Every dispatch recommendation prints exact arithmetic (e.g., `CHC Lahunipara: 6+10+115+15 = 146m [SKIP: No 24x7 CT under 10 Dec 2026 SOP] → JP Hospital: 75+6+0+0 = 81m [ACK]`). Zero hidden weights or opaque neural logits.
2. **Auditability (`F-14`):** Every routing output, `ACK`, `DECLINE`, `override`, `reveal`, and `eDAR` auth event appends to the SHA-256 hash-chained `audit_events` ledger (`CERT-In` 180d retention) — enabling post-hoc inquiry by SHAS, Police, or court.
3. **Contestability:** Hospitals flagged for repeated `CT:DOWN` declines (`R-03`) receive timestamped records to rebut legitimate scanner maintenance outages before any NHM administrative action. Locked `Rah-Veer` helpers (`reveal_tries == 5`) escalate to human DEC review instead of silent forfeiture.

---

## 5. Misuse & Adversarial Scenarios

| Misuse Scenario | Harm Potential | Built-In Safeguard |
|---|---|---|
| **Private Hospital `CT:DOWN` Gaming (`R-03`)** | Cherry-picking profitable cases, dumping severe RTAs | Logged `DECLINE` rows feed monthly NHM GJAY empanelment audits; paramedic drop-off check (`F-10`) catches false `CT:Y` |
| **Staged / Collusive Fake Crash (`R-04`)** | Fraudulent `₹25,000 Rah-Veer` PFMS siphon | 3-party quorum + `msisdn_hmac` `5/yr` cap + `(±500m, ±15m)` dedupe + police `eDAR`/DEC verification |
| **Bystander Extortion / Receipt Hijack (`R-11`)** | Corrupt insider steals SMS receipt to claim reward | Pre-arrival only exposes `p24` hash; peppered `SHA-256` single-use reveal + PIN stripped in gateway RAM |
| **Algorithmic Framing as "AI Doctor" (`R-05`)** | Unregulated clinical reliance + `CDSCO` violation | `mdsw_boundary: "logistics_only"` in `API-12`, forbidden-term CI check, non-diagnostic UI banner |
| **SMS Flood / DLT Exhaustion (`R-08`)** | Disables district emergency SMS quota | Token-bucket rate limit per `msisdn_hmac` + ASCII GSM-7 only + telecom operator throttling |
| **Surveillance / Voiceprint Creep (`M-02`)** | Retaining panic audio leaks identity | Zero audio retention on disk/DB; RAM-only ephemeral call to Bhashini when user explicitly opts in |

---

## 6. Alignment with **MeitY India AI Governance Guidelines** (Seven *Sutras*)

Mapped directly to MeitY's IndiaAI Mission governance framework (seven guiding principles / *Sutras*):

| MeitY Principle (*Sutra*) | RAHAT-SETU v2.1 Concrete Implementation |
|---|---|
| **1. Trust as the Foundation** | Tamper-evident hash-chained audit trail (`F-14`), `Rule 02` honest failure-mode table in README/deck, `SIMULATED_SEED` labels everywhere |
| **2. People First** | Zero citizen hardware/app barrier (`2G` keypad + `4-tap <6 s` icons), MV Act s.134A helper protection, `PM-RAHAT` zero-deposit / zero-biometric admission |
| **3. Innovation over Restraint** | Uses open Indian DPI (`DIGIPIN`, `FHIR R4`, `Bhashini`) and intentionally stays non-MDSW (`CDSCO Jul 2026`) to pilot rapidly within existing laws |
| **4. Fairness & Equity** | Ownership-neutral `ETDC` routing (`GOVT` = `GJAY_PVT`), Odia + universal icon UI, rural NH-143 mining-belt focus, zero demographic features in scoring |
| **5. Accountability** | Clear named human owner at every step (`108` EMT, PMAM, ER MD, Police SI, DEC); automated `T-6h` nudges; NHM audit log for hospital refusals |
| **6. Understandable by Design** | Non-ML deterministic `M-01`/`M-03` with plain-text 1-line `skip_reason`, explicit `ETDC` math breakdown, public test vectors (`39J-49L-L8T4`, `80/38/32/65/62 B`) |
| **7. Safety, Resilience & Sustainability** | Multi-layer offline degradation (4G→2G SMS→Phase-2 LoRa; Bhashini→4-tap icons; OSRM→local matrix; WebGL→SVG); lightweight CPU-only stack (tiny carbon & `₹3.56L/yr` pilot footprint!) |

*Binding Indian Legal Interplay:* Aligned with **DPDP Act 2023 / Rules (May 2027 enforcement timeline)**, **CERT-In 2022 Directions** (180d logs, 6h incident reporting runbook), and **IT Rules** provenance transparency (`SIMULATED_SEED` disclosure).

---

## 7. EU AI Act Risk-Tier Analog (Global Reference / Scale Note)

RAHAT-SETU is designed **for India**, not deployed in the EU. For global/BIMSTEC benchmarking (Slide 9):
- **MVP (`M-01` deterministic router + `M-03` regex rules):** Not an ML/AI system under strict narrow-statistical definitions; if evaluated analogously as *dispatch/emergency-service triage-support infrastructure* (Annex III §5(d) *emergency calls dispatch* when ML-based), any **future** ML upgrade (`v2+`) should be treated conservatively as **High-Risk** — requiring conformity documentation, human oversight, bias audits, and transparency logs (all already built into our v2.1 blueprint!).
- **Optional `M-02` Bhashini ASR:** Used strictly as assistive transcription with mandatory human icon confirmation (**limited-risk transparency tier**; users clearly informed when voice-to-text is active).
