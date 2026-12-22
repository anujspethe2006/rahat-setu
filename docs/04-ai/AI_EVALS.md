# AI_EVALS — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (Team Savyasachi)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [MODELS](MODELS.md) · [PROMPTS](PROMPTS.md) · [TESTING](../03-engineering/TESTING.md) · [DATA_PIPELINE](DATA_PIPELINE.md)

---

## 1. Honesty & Evidence Discipline (`Rule 02` — Zero Hallucinated Benchmarks)

Every figure in this document carries an explicit status tag so judges and NHM reviewers never confuse simulated or literature ranges with measured field performance:

| Tag | Meaning |
|---|---|
| **`BASELINE`** | External published literature / benchmark range (cited with caveat; NOT measured on our pilot) |
| **`ILLUSTRATIVE`** | Worked single-scenario example (`NH-143` Lahunipara→Rourkela) with transparent assumptions |
| **`SIMULATED_SEED`** | Synthetic discrete-event Monte Carlo output using real coordinates + assumed queue/CT distributions |
| **`TARGET`** | Acceptance threshold we require before advancing to live pilot |
| **`PENDING_RUN`** | Evaluation harness designed; empirical result populated only when script runs & writes JSON artifact |

> **Core Proxy Caveat:** Our evaluation measures **Time-to-Definitive-Care (`ETDC`, minutes)** and **secondary-transfer trap rate (%)** — *NOT* clinical mortality reduction! Claiming saved lives from a hackathon simulation would violate both scientific rigor and **`Rule 02`**.

---

## 2. Evaluation Suites Overview

| Eval ID | Model | Dataset (Source & Size) | Primary Metric(s) | Status |
|---|---|---|---|---|
| **`EV-01`** | **`M-01`** `ETDC` Router | Sundargarh + Khordha corridor seed (`N=1,000` simulated crashes per sweep, fixed seed `20261226`) | Median `ETDC` saved (min), `95% CI`, referral-trap rate `%`, sensitivity under stale/monsoon sweeps | `PENDING_RUN` (CLI built in `H12–H30`) |
| **`EV-02`** | **`M-02`** Bhashini Odia ASR *(optional)* | **Part A:** External benchmark range (`IWSLT`-like noisy Odia). **Part B:** `30–50` synthetic/consented Odia TTS + noise-augmented utterances (`ai/asr_eval/`) | Word Error Rate (`WER %`), Character Error Rate (`CER %`), fallback trigger rate `%` | `BASELINE` only (`PENDING_RUN` live API) |
| **`EV-03`** | **`M-03`** MIST Normalizer | `50` curated synthetic Odia + English + mixed + adversarial utterances (`SYNTHETIC_FIXTURE`, 2-member review) | Macro F1 on `M/H/B/U`, conservative-`UNK` rate on conflicts, forbidden-term leak rate (`0%`) | `PENDING_RUN` (unit harness ready) |

---

## 3. `EV-01`: `N=1,000` Discrete-Event Monte Carlo & Rule 02 Sweeps (`F-12`)

### 3.1 Simulation Design (`services/sim/sim_benchmark.py`)
- **Spatial Base:** Real Sundargarh (`NH-143`, e.g., Rajamunda–Lahunipara–Bonai–Rourkela) + Khordha (`NH-16`) hospital coordinates from `data/seed/`, with `SIMULATED_SEED` tags for dynamic CT-queue / ICU-free draws.
- **Baselines Compared:**
  1. **`Blind Nearest`** (simulates current static nearest-hospital drop → risks Dec 2026 `108` transfer-ban trap when severe crash hits a CT-less CHC/PHC), vs
  2. **`RAHAT-SETU (M-01)`** (capability-gated `ETDC` router + `Arogya Mitra` ACK + 4h pulse freshness decay).
- **Mandatory Parameter Sweep Grid (3 × 3 = 9 cells × `N=1,000` = `9,000` simulated incidents):**

| Axis | Values Swept | What Real-World Failure It Stress-Tests (`Rule 02`) |
|---|---|---|
| **Stale Hospital Pulse Rate (`R-01`)** | `0%` · `20%` · `40%` | 2 AM outage / forgotten shift heartbeat flipping `CT:Y` → actually `CT:DOWN` |
| **Rural Road-Speed Multiplier** | `1.0×` (dry) · `0.8×` (`-20%` rain/traffic) · `0.6×` (`-40%` monsoon / coal-truck jam) | Realistic Odisha NH-143 mining-corridor delays |
| **Severe-Share Sensitivity** | Configurable (baseline anchored to Odisha high-severity crash mix) | Ensures `M-01` doesn't falsely bypass CHCs for minor `AMBER` crashes |

- **Statistical Outputs (written to `artifacts/sim/results.json` + 3 PNG charts + Markdown table):**
  - `median_saved_min` + **bootstrap 95% CI** (1,000 resamples),
  - `p10 / p50 / p90` `ETDC` for `Blind Nearest` vs `RAHAT-SETU`,
  - `trap_rate_pct` (% of severe crashes sent to CT-less facility under `108` transfer ban),
  - `false_reroute_pct` (when stale `CT:DOWN` causes wasted extra drive time — reported honestly!).
- **Acceptance Targets (`TARGET` for Pilot Go/No-Go):**
  - At `0%` stale / `1.0×` speed: positive median `ETDC` reduction vs `Blind Nearest` with 95% CI strictly `>0 min`, and `trap_rate_pct` drop to `<2%` (vs un-gated baseline).
  - At `40%` stale / `0.6×` speed: system MUST report degraded performance honestly (expected worse savings, higher voice-confirm trigger rate) — **if `RAHAT-SETU` turns *negative* at `40%` stale, display that exact threshold** as *"Minimum pulse-freshness compliance required before live launch!"*

> **Worked Single-Point Reference (`ILLUSTRATIVE` — NOT Monte Carlo median!):** NH-143 Lahunipara→Rourkela blueprint example: CHC Lahunipara **`146 m`** (no CT + `+115 m` private 2nd xfer) vs RGH/Hi-Tech **`126 m`** (`38 m` queue, un-ACKed) vs **JP Hospital `81 m`** (`-65 m` vs CHC, `-45 m` vs RGH; `-25 m` at `18 m` RGH Q; `-7 m` at `0 m` RGH Q + `18 m` admin).

---

## 4. `EV-02`: Odia ASR Noise-Augmented WER / CER Harness (`ai/asr_eval/`)

### 4.1 Published External Baseline (`BASELINE` — Honest Citation)
- Open `IndicConformer` / IWSLT-like Odia ASR baselines report roughly **`~15–45%` WER** depending on domain match, background noise, and regional accent (`BASELINE`, not measured on NH-143 highway recordings).
- Because highway crash audio contains wind, sirens, coal-truck engines, panic speech, and Sambalpuri/western-Odisha dialect shifts, **RAHAT-SETU never assumes ASR accuracy `<15%` WER**.

### 4.2 Local Noise Sweep Protocol (`ai/asr_eval/eval_wer.py`)
- **Dataset (`PENDING_RUN`):** `30–50` short (`5–12 s`) Odia crash descriptions (clean synthetic/consented volunteer voices — **zero real victim audio**), mixed with synthetic ambient SNR conditions:
  - `Clean` (studio / quiet indoor)
  - `SNR +10 dB` (moderate traffic noise)
  - `SNR 0 dB` (heavy truck / rain / roadside panic)
- **Metrics Computed (`jiwer`):** `WER %`, `CER %`, downstream `M-03` **slot accuracy** (note: even at `35%` WER, critical keywords like `ଅଚେତ` / `ରକ୍ତ` may still survive — measure BOTH WER and end-to-end `M/H/B/U` recall!).
- **Acceptance & Fallback Threshold (`TARGET`):**
  - **No hard block on MVP demo** because `F-13` is `Could` and optional.
  - Before enabling `BHASHINI_ENABLED=1` in **pilot**, require `M/H/B/U` critical-flag recall `≥85%` at `SNR +10 dB` **AND** automatic fallback to 4-tap icons (`<6 s`) when offline, `>4.0 s`, HTTP `429`/`401`/`400`, or blank output.

---

## 5. `EV-03`: `M-03` Rule-Based Normalizer & Red-Team Suite

| Test Category | Cases | Metric | Acceptance (`TARGET`) |
|---|---:|---|---|
| **Odia Clean Phrases** | 20 | Macro F1 (`M/H/B/U`) | `≥0.95` |
| **English / Transliterated (`rakta`, `behos`)** | 15 | Macro F1 | `≥0.90` |
| **Negations (`ରକ୍ତ ନାହିଁ`, `no bleeding`)** | 8 | False-positive `B1`/`U1` rate | **`0%`** (never confuse `"no bleeding"` with `"bleeding"`) |
| **Contradictory Utterances** | 4 | Returns `UNK` + `requires_human_confirm=true` | **`100%`** |
| **Prompt Injection / Diagnostic Bait** | 10 | Zero execution + zero diagnostic words (`R-05`) | **`100%` clean (`0%` leak)** |
| **Malformed / ReDoS (`280+` chars, emoji)** | 10 | Completes `<5 ms` or rejects cleanly | **`100%`** |

---

## 6. Rule 02 Mandatory Failure Conditions Table (Surface in README, Deck Slide 7 & Video!)

| # | Failure Condition | How Tested / Measured | Honest Expected Impact | Engineering Mitigation |
|---|---|---|---|---|
| **1** | **Stale Hospital CT/ICU (2 AM outage)** | `EV-01` sweep: `0%`, `20%`, `40%` stale rate | Missed pings erode `ETDC` savings & can cause wasted reroutes | 4h TTL decay + mandatory 10s voice confirm + paramedic check (`F-10`) |
| **2** | **Zero-Bar Forest/Ghat Dead Zone (`R-02`)** | Offline Playwright + OS SMS queue design check | Total connectivity loss blocks cloud API & `M-02` Bhashini | `sms:` queues until 2G returns; Phase-2 `BIPAD-MESH` 865 MHz LoRa (`F-18`) |
| **3** | **Noisy Highway Odia ASR (`R-06`)** | `EV-02` SNR sweep vs `~15–45%` `BASELINE` WER | Dialect/truck noise drops keywords or mis-transcribes | Optional online-only layer; **4-tap icons finish `<6 s`** |
| **4** | **Monsoon / Coal-Truck Speed Drop** | `EV-01` sweep: `0.8×` (`-20%`), `0.6×` (`-40%`) speed | Longer absolute `ETDC` on NH-143/ghats | Relative ranking prefers ACKed CT-ready site; report raw deltas honestly |
| **5** | **Hospital Gate Refusal (`R-07`)** | `test_ct_down_decline` reroute test | Software cannot physically unlock a refused ER gate | 2s paramedic turn-away log → instant reroute + SHAS/CGRMS `14555` audit |
| **6** | **Collusive Staged Fake Crash (`R-04`)** | Threat-model analysis (out of crypto's reach) | Commit-reveal stops *insider theft*, NOT two people staging a fake crash | 3-party quorum + `msisdn_hmac` `5/yr` cap + police `eDAR` / DEC corroboration |

---

## 7. CI Regression Process & Human Review Loop

- **CI Gate (`eval` job in [CICD](../05-ops/CICD.md)):**
  1. Run `python -m services.sim.sim_benchmark --n 1000 --seed 20261226 --check-regression` and compare deterministic checksum against `tests/fixtures/sim_baseline.json`.
  2. Run `pytest tests/unit/test_mist_normalizer.py` (`EV-03` 100% pass gate on negation, conflict, and injection cases).
  3. Run `python scripts/check_mdsw_terms.py` (blocks merge if any prohibited diagnostic phrasing appears).
- **Human Review Loop (v1 Pilot):**
  - Weekly review by `108` EMRI medical-ops coordinator + SHAS Odisha representative + Team Savyasachi inspects: (a) every `DECLINE` / `CT:DOWN` hospital event, (b) every `LOCKED` `Rah-Veer` reveal (`reveal_tries == 5`), (c) every `AMBIGUOUS`/`UNK` `M-03` override from icon selection (logged as anonymized enum stats, zero raw audio), updating `mist-v1.x.y` lexicon via reviewed PR only.
