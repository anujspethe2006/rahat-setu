# ADR-0003 — Deterministic Non-ML `ETDC` Scorer (Strict Non-MDSW Regulatory Boundary)
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Suraj Saggam & Rishabh Shah** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [ARCHITECTURE](../ARCHITECTURE.md) · [TECH_STACK](../TECH_STACK.md) · [API_SPEC](../API_SPEC.md) · [PROJECT_BRIEF](../../00-overview/PROJECT_BRIEF.md)

---

- **ADR ID:** `ADR-0003`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Suraj Saggam, Rishabh Shah (Lead), Anuj Pethe
- **Related IDs:** `F-05`, `F-11`, `F-12`, `M-01`, `M-02`, `M-03`, `API-03`, `API-12`, `R-05`

## 1. Context & Problem Statement
On **21 July 2026**, CDSCO issued guidance `CDSCO/MD/GD/MDSW/01/2026` governing **Medical Device Software (MDSW) / SaMD**. Any system claiming to diagnose traumatic brain injury, predict mortality, or autonomously triage clinical severity enters Class B/C medical-device licensing — blocking a 90-day state pilot for years. Meanwhile, Odisha's **10 Dec 2026 `108` SOP** prohibits `108` ambulances from making secondary transfers of stable patients, turning nearest CT-less clinics (e.g., `CHC Lahunipara`, 6m drive, no CT) into fatal referral traps (`67.7%` India inter-hospital referral rate).

## 2. Decision Drivers
- Stay **100% outside `CDSCO/MD/GD/MDSW/01/2026`** (`mdsw_boundary: logistics_only`).
- Make every hospital `SKIP` / `WINNER` decision **auditable in one human-readable line** for `108` paramedics and NHM reviewers.
- Model the exact Dec 2026 Odisha `108` transfer-ban penalty cleanly without hallucination.
- Support rapid `N=1,000` Monte Carlo sensitivity sweeps (`F-12`).

## 3. Considered Options
1. **ML / GBDT trauma mortality & routing predictor**
2. **LLM-based triage & hospital selector**
3. **Pure deterministic `ETDC` formula (`M-01`):**
   `ETDC(h) = T_drive + T_queue + T_2nd_xfer (if cap missing) + T_admin (un-ACKed)`
   with clinician-tunable hard gate on `(U1 | B1 | M2+H0)` → requires `has_CT_24x7` AND `trauma_team`, else adds `T_2nd_xfer = 45m private ambulance wait + T_drive(h → tertiary)`.

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| ML / GBDT predictor | Can learn subtle patterns once huge labelled data exists | Unexplainable at 2 AM; **triggers MDSW risk (`R-05`)**; Odisha currently lacks clean linked trauma labels |
| LLM triage router | Impressive demo buzz | Hallucinations unacceptable for routing; latency; **triggers MDSW (`R-05`)**; per-call `₹` cost |
| **Deterministic `ETDC` (`M-01`, Chosen)** | Zero hallucination, instant `<10 ms`, 1-line explanation, clinician-tunable, **clean non-MDSW logistics boundary** | Requires honest calibration of `T_queue`, `T_admin`, and `4h` freshness decay (`R-01`) |

## 5. Decision Outcome
**Chosen option:** **Option 3 — Deterministic Non-ML `ETDC` (`M-01`).**

On the NH-143 Lahunipara worked example, `M-01` rejects **CHC Lahunipara (`146m`: 6+10+115+15)**, ranks **RGH / Hi-Tech (`126m`: 70+38+0+18)** as Backup #2, and routes to **JP Hospital Dandiapali (`81m`: 75+6+0+0)** — saving up to `65m` illustrative (`-25m` at moderate 18m RGH queue, `-7m` at zero RGH queue). `API-12` (`/v2/health`) and `API-03` explicitly return `"mdsw_boundary": "logistics_only"`.

### Consequences
- **Positive:** Immediate pilot eligibility without CDSCO SaMD hold; full transparency for paramedics, doctors, and RTI/NHM audits.
- **Negative / Residual Risk:** Marketing/pitch copy must **never** drift into diagnostic claims (`R-05`); human clinician/paramedic always retains override authority. Any future clinical decision support requires a separate CDSCO Class B/C track.
- **MVP vs v1:** Identical formula in both; MVP uses corridor matrix + Haversine fallback, v1 adds self-hosted OSRM `5.x` + CDMO-calibrated queue/speed priors.

## 6. Verification / Exit Test
- Unit test `test_router.py` asserts exact NH-143 outputs (`146m REJECT`, `126m BACKUP_2`, `81m WINNER`) plus sensitivities (`106m` → `-25m`, `88m` → `-7m`).
- CI grep check flags banned diagnostic phrases (`"diagnoses"`, `"predicts TBI"`, `"clinical triage AI"`) inside API strings and UI labels.
