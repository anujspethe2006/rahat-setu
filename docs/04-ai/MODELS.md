# MODELS — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (Routing, Sim & ASR Lead, Team Savyasachi)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PROMPTS](PROMPTS.md) · [AI_EVALS](AI_EVALS.md) · [DATA_PIPELINE](DATA_PIPELINE.md) · [RESPONSIBLE_AI](RESPONSIBLE_AI.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Deliberate Non-ML Core & Regulatory Boundary

**RAHAT-SETU v2.1 intentionally does NOT put a black-box LLM or ML classifier on the critical Golden Hour dispatch path.** Under India's final medical device software guidance **`CDSCO/MD/GD/MDSW/01/2026` (21 Jul 2026)**, software limited to **administrative, EHR, and logistics coordination without diagnostic or therapeutic claims** stays **outside MDR 2017 licensing**. Using deterministic, clinician-tunable rules (`M-01`, `M-03`) keeps the MVP:
1. **100% auditable** by NHM/SHAS, `108` EMRI, and District Magistrates,
2. **100% offline-reproducible** (`Rule 03`), and
3. **100% outside MDSW diagnostic classification** (`R-05`).

| ID | Component | Type | Critical Path? | Deployment | External Licence / Basis |
|---|---|---|---|---|---|
| **`M-01`** | `ETDC` Capability-Gated Heuristic Scorer | **Deterministic non-ML algorithm** | **Yes** (`F-05`, `F-11`, `F-12`) | On-server / local Python (zero GPU) | Team Savyasachi (MIT) |
| **`M-02`** | Bhashini Dhruva `IndicConformer` Odia ASR | **Neural ASR (cloud, optional)** | **No** (`F-13`, `Could`) | Cloud HTTPS (`dhruva-api.bhashini.gov.in`) | Open/Govt DPI (`bhashini.gov.in`) |
| **`M-03`** | Rule-Based MIST Text Normalizer | **Deterministic lexicon/regex parser** | **No** (supports `F-13`, `F-08`) | Local Python (zero GPU, zero LLM) | Team Savyasachi (MIT) |

---

## 2. Model Card — `M-01`: Deterministic `ETDC` Heuristic Scorer

### 2.1 Overview & Formula
- **Task:** Rank candidate hospitals by Estimated Time to Definitive Care (`ETDC`, minutes) under Odisha's **10 Dec 2026 `108` secondary-transfer ban**, rejecting CT-less facilities for severe crash flags.
- **Model Name / Version:** `rahat-etdc-scorer v1.0.0` (`services/routing/etdc_router.py`).
- **Formula (non-ML, clinician-tunable config):**
  ```text
  ETDC(h) = T_drive(scene, h)
          + T_queue(h)
          + T_2nd_xfer(h)    # if severe flag (U1 | B1 | M2+H0) AND !(has_ct_24x7 && trauma_team)
          + T_admin(h)       # un-ACKed administrative intake penalty (e.g., 18 min illustrative)
          + T_stale(h)       # freshness-decay penalty if last_pulse_at > 4h TTL (R-01)
  ```
  - Odisha `108` transfer-ban rule: when `T_2nd_xfer` triggers, `T_2nd_xfer = T_pvt_wait (45 min illustrative) + T_drive(h -> nearest_tertiary_with_CT)`.
- **Why Chosen:** Deterministic replay, exact 1-line `skip_reason` explanation for `108` EMTs (`"SKIP CHC Lahunipara (No CT)"`), zero training-data bias risk, zero MDSW drift.
- **Alternatives Rejected:**
  - *Black-box XGBoost / GNN travel-time predictor:* Unexplainable to NHM committees, requires historical Odisha trauma-outcome labels we do not hold, risks `CDSCO` scope creep if predicting mortality.
  - *Naive "Nearest Hospital" GPS routing:* Causes the **67.7%** inter-hospital referral trap (`CHC Lahunipara` `6m` drive → **`146m`** `ETDC` vs JP Hospital **`81m`**, illustrative NH-143 scenario).

### 2.2 Specification Table
| Attribute | Value |
|---|---|
| **Inputs** | Incident `geo_point` + logistics flags `{M, H, B, U}` + Hospital roster (`E-02`: `has_ct_24x7`, `trauma_team`, `icu_free`, `ct_queue_min`, `last_pulse_at`, `ack_status`) + OSRM/matrix drive times |
| **Outputs** | Ranked list of `{hospital_id, etdc_min, components, skip_reason, require_voice_confirm, data_source}` |
| **Latency** | `<10 ms` p50 / `<35 ms` p95 for 25–789 hospitals (`TARGET`, in-memory matrix) |
| **Cost per Call (`₹`)** | **`₹0.0000`** (CPU-only inside FastAPI process; OSRM self-hosted `ODbL`) |
| **Context / Input Limits** | Tested up to 1,000 candidate facilities per query (covers all ~789 GJAY private + govt Odisha sites) |
| **Fallback** | If OSRM HTTP times out (`>800 ms`), falls back to cached corridor matrix + Haversine × road-winding factor (`1.35×`, flagged `routing_source="HAVERSINE_FALLBACK"`) |
| **On-Device vs Cloud** | Server-side API (`API-03`) & offline CLI (`F-12`); zero GPU |
| **Indic Performance** | Language-independent (numeric coordinates + ASCII code enums; UI renders `skip_reason` via `en.json`/`or.json`) |

### 2.3 Intended Use, Limitations & Out-of-Scope
- **Intended Use:** Pre-hospital **logistics routing decision support** assisting `108` EMRI dispatchers and paramedics to select an open, CT-capable facility and notify its `Arogya Mitra` desk.
- **Limitations:** Output accuracy depends on `last_pulse_at` freshness (`R-01`), road-speed multipliers (monsoon/coal-truck jams), and gate compliance (`R-07`). Queue and transfer-wait times in the MVP seed are **`SIMULATED_SEED` / illustrative** until pilot telemetry arrives.
- **Out-of-Scope / Prohibited:** Must NOT override a paramedic's live scene judgement, perform clinical diagnosis, or predict patient survival probability.

---

## 3. Model Card — `M-02`: Optional Bhashini `IndicConformer` Odia ASR (`F-13`)

### 3.1 Overview
- **Task:** Optional online speech-to-text transcription of short (`≤15 s`) Odia (`or`) bystander/caller descriptions on smartphones or IVR recordings, feeding `M-03` strictly to pre-fill non-diagnostic icon selections for human confirmation.
- **Model Name & Provider:** **Bhashini Dhruva API** (`https://dhruva-api.bhashini.gov.in`) hosting AI4Bharat **`IndicConformer`** Odia (`sourceLanguage: "or"`). *(Exact deployed model/service ID resolved dynamically via Bhashini ULCA pipeline config call at runtime — never hardcode an expiring hash.)*
- **Why Chosen:** National public Digital Public Infrastructure (DPI), supports Odia natively, avoids sending Indian crash audio to foreign cloud vendors (`DPDP` India residency), free/subsidized for PoC via DIBD/Bhashini onboarding portal (`bhashini.gov.in`).
- **Alternatives Rejected:**
  - *OpenAI Whisper `large-v3` (cloud API):* Cross-border data transfer friction, higher cost per minute, weaker low-resource Odia dialect fidelity than Indic-specialized Conformer models.
  - *On-device Whisper `tiny`/`small` (`~75–240 MB`):* Impossible inside `<50 KB` `field-pwa` budget (`F-03`) and exceeds RAM/storage on rural Android Go phones.
  - *Commercial third-party Odia ASR:* Adds recurring SaaS dependency for an optional `Could` feature when 4-tap icons finish in `<6 s`.

### 3.2 Specification Table
| Attribute | Value |
|---|---|
| **Inputs** | Base64-encoded mono WAV/FLAC/OGG (`16 kHz`, max `15 s` clip / `≤500 KB`), `sourceLanguage: "or"`, raw inference key in header (no `Bearer` prefix) |
| **Outputs** | UTF-8 Odia transcript string (ephemeral in RAM; discarded after `M-03` extraction) |
| **Latency** | `~1.0–3.0 s` RTT over 3G/4G (`BASELINE` cloud estimate; hard client timeout **`4.0 s`**) |
| **Cost per Call (`₹`)** | **Official Bhashini PoC portal:** subsidized/`₹0` for research/hackathon PoC (`bhashini.gov.in`). **Commercial/TSP reference** *(third-party wrapper pricing, `BASELINE`)*: `~₹0.33–₹0.55/min` → **`~₹0.08–₹0.14` per 15 s clip**. Verify production SLA/TSP terms before pilot. |
| **Audio Limit / Context** | Hard cap `15 s` clip (prevents silence upload / timeout / abuse) |
| **Fallback (`R-06`)** | **Mandatory 4-tap icon grid (`<6 s`)** triggers automatically on: offline mode, HTTP `429` (`ERR_RATE_LIMIT`), `401` (`ERR_INVALID_KEY`), `400` (`ERR_LANG_UNSUPPORTED`), timeout `>4.0 s`, or empty/garbled transcript |
| **On-Device vs Cloud** | Cloud-only (`BHASHINI_ENABLED=0` default in offline MVP demo) |
| **Indic Performance (`BASELINE`)** | Published open `IndicConformer` / IWSLT-like Odia benchmarks report **`~15–45%` WER under noisy / accented / conversational conditions** (`BASELINE` external range, **NOT** our measured highway score — see [AI_EVALS](AI_EVALS.md)). Expect higher WER near tipper trucks, wind, and Sambalpuri/western-Odisha accents. |

### 3.3 Intended Use, Limitations & Out-of-Scope
- **Intended Use:** Convenience accelerator only (`Could` priority `F-13`) that pre-highlights candidate `M/H/B/U` icon buttons; **user or dispatcher MUST visually/audibly confirm before dispatch**.
- **Limitations:** Completely unavailable in 2G/zero-bar forest dead zones (`R-02`), degrades sharply under highway traffic noise and panic speech, and cannot distinguish nuanced regional tribal languages (Kui, Santali, Mundari).
- **Out-of-Scope:** Never store raw bystander voice recordings in production DB (privacy/voiceprint PII under `DPDP`). Never feed raw unconfirmed ASR output straight into dispatch escalation without icon/human confirmation.

---

## 4. Model Card — `M-03`: Deterministic Rule-Based MIST Text Normalizer

### 4.1 Overview
- **Task:** Extract structured, **non-diagnostic** pre-arrival logistics flags (`M`: Mechanism, `H`: Helmet status, `B`: Visible bleeding, `U`: Unresponsive/awake) from an optional `M-02` Odia transcript or English/Hinglish/Odlish short text note — strictly a helper for `F-08` (`Observation` admin note) and `M-01` gate flags.
- **Model Name / Version:** `rahat-mist-rules v1.0.0` (`services/codec/mist_normalizer.py`).
- **Why Chosen:** Zero hallucination, zero prompt-injection execution surface, `<1 ms` CPU latency, transparent versioned keyword table (see [PROMPTS](PROMPTS.md)), **stays 100% outside `CDSCO/MD/GD/MDSW/01/2026`**.
- **Alternatives Rejected:**
  - *LLM extraction (`GPT`/`Gemini`/`Llama-3`):* Non-deterministic, requires network or GPU, introduces prompt-injection & medical-hallucination risks (`R-05`), and adds per-call `₹` cost for extracting 4 boolean/enum flags!
  - *Fine-tuned IndicBERT classifier:* Requires thousands of labelled real Odia crash transcripts (unavailable ethically pre-pilot) without beating deterministic lexicons for 4 explicit keywords.

### 4.2 Specification Table
| Attribute | Value |
|---|---|
| **Inputs** | Normalized UTF-8 text string (`≤280` chars, NFKC-normalized, control chars stripped) + `lang ∈ {"or", "en", "mixed"}` |
| **Outputs** | Strict JSON enum `{M: "M0\|M1\|M2\|UNK", H: "H0\|H1\|UNK", B: "B0\|B1\|UNK", U: "U0\|U1\|UNK", matched_rules: [...], confidence_band: "EXACT\|AMBIGUOUS\|NONE", non_diagnostic_notice: true}` |
| **Latency** | `<1 ms` p99 (`TARGET`, pure Python compiled regex) |
| **Cost per Call (`₹`)** | **`₹0.0000`** |
| **Context Limit** | Hard truncate/reject at `280` chars (blocks ReDoS & memory abuse) |
| **Fallback** | Any ambiguous/conflicting match (e.g., negation `"ରକ୍ତ ବାହାରୁନି"` / `"no bleeding"`) sets field to `UNK` and prompts the 4-tap icon selector — **fails conservatively toward human check** |
| **On-Device vs Cloud** | Runs locally in Python (and mirrored tiny JS subset optional in `field-pwa`) |
| **Indic Performance** | Exact deterministic recall on curated Odia/English lexicons; degrades gracefully to `UNK` on unseen slang/dialect (`PENDING_RUN` eval in [AI_EVALS](AI_EVALS.md)) |

### 4.3 Intended Use & Non-MDSW Boundary Confirmation
- `M-03` **never** computes a Glasgow Coma Scale (GCS) score, triage diagnosis, injury severity score (ISS), or probability of internal bleed.
- Negation-aware conservatism: if a phrase matches negation + symptom, it outputs `B0`/`U0` only when clear; if contradictory cues appear in one clip, it marks `UNK` and emits `requires_human_confirm = true`.
- Severe-gate interaction with `M-01`: `UNK` on `U` or `B` triggers the same conservative **"check CT-capable facility"** prompt to the `108` paramedic unless the EMT explicitly confirms minor/stable status.
