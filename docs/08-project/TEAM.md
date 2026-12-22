# TEAM — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [HACKATHON_PLAN](../00-overview/HACKATHON_PLAN.md) · [BACKLOG](BACKLOG.md) · [PITCH](../00-overview/PITCH.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)

---

## 1. Team Savyasachi Roster (3 Members — Unstop Limit: 1–4)

| Name | Role | Primary Domain & Deliverables | Pitch Speaker Slot |
|---|---|---|---|
| **Rishabh Shah** | **Team Lead · Backend, Security, Interop & Governance** | FastAPI `0.168.x` (`API-01..API-12`), `sms_codec.py` (`F-01`), `commit_reveal.py` (`F-04`), `Temp-UUID → ABHA` (`F-07`), `FHIR R4`/`eDAR`/`TMS 2.0` (`F-08`), `24h/48h` SLA (`F-09`), `audit_chain.py` (`F-14`), CI/`tests/security/`, `README.md`, legal/procurement (`CDSCO`/`DPDP`/`GeM`), final Unstop upload | Act 1 (Villain), Act 2 (Hero/Novelty), Act 5 (Close) |
| **Suraj Saggam** | **Geo, Routing, Simulation, Data & Economics** | `DIGIPIN` (`F-02`), `etdc_router.py` (`F-05`, `M-01`), `data/seed/` Sundargarh/Khordha hospitals, `sim_benchmark.py` (`F-12` + Rule 02 sweeps), optional Bhashini Odia ASR eval (`F-13`, `M-02`/`M-03`), `F-16` roadmap, drift audit of every ₹ / stat across docs, incognito Drive link QA | Act 4 (Monte Carlo, Rule 02 Failures, ₹ Unit Economics) |
| **Anuj Pethe** | **Frontend Console, `<50 KB` Field PWA, Video & Deck** | `apps/field-pwa/` (`F-03`), `apps/web/` Split-Screen Dispatch Race (`F-11`), `Arogya Mitra` 1-tap Desk (`F-06`), 2s EMT drop-off modal (`F-10`), Police SI SLA Console & Attack-Demo Drawer, Family Odia SMS preview (`F-15`), `2:00` Demo Video (`20s/70s/30s`), `≤10-slide` Pitch Deck (`PDF`/`PPTX`) | Act 3 (Live Offline Demo Walkthrough) |

*(No 4th member during the hackathon; post-shortlist 90-day pilot adds part-time `0.25 FTE` Odisha field coordinator + legal/trauma advisors via CoERS / IIT Bhubaneswar.)*

---

## 2. RACI Matrix by Workstream

*Legend: **R** = Responsible (does the work) · **A** = Accountable (final sign-off, strictly 1 per row!) · **C** = Consulted · **I** = Informed.*

| Workstream | Rishabh Shah (Lead) | Suraj Saggam | Anuj Pethe |
|---|:---:|:---:|:---:|
| **Product Scope & `PROJECT_BRIEF` IDs** | **A / R** | C | C |
| **OpenAPI Contract (`api/openapi.yaml`) & DB Schema (`E-01..E-10`)** | **A / R** | C | C |
| **2G Codec, Commit-Reveal Crypto & Security Tests (`F-01`, `F-04`, `F-14`)** | **A / R** | I | C |
| **`DIGIPIN`, Seed Hospitals & `ETDC` Router (`F-02`, `F-05`, `M-01`)** | C | **A / R** | I |
| **Monte Carlo Sim & Rule 02 Failure Sweeps (`F-12`)** | C | **A / R** | I |
| **Optional Odia ASR Eval (`F-13`, `M-02`/`M-03`)** | I | **A / R** | C |
| **`FHIR R4` / `eDAR` / `TMS 2.0` & SLA Backend (`F-07`, `F-08`, `F-09`)** | **A / R** | I | C |
| **Field PWA `<50 KB` & Ops Console UI (`F-03`, `F-06`, `F-10`, `F-11`, `F-15`)** | C | C | **A / R** |
| **CI/CD, Fresh-Clone Test & 8-Section `README.md`** | **A / R** | C | C |
| **Stats / ₹ Drift Audit (Zero Inconsistency Gate)** | C | **A / R** | C |
| **2:00 Demo Video & ≤10-Slide Pitch Deck** | C | C | **A / R** |
| **Unstop Submission & Incognito Drive Verification** | **A / R** | R | C |
| **Post-Hackathon Compliance (`CDSCO`, `DPDP`, `PROCUREMENT`)** | **A / R** | C | I |

---

## 3. Communication Cadence (92h Sprint & Post-Hackathon Pilot)

| Ritual | Cadence | Duration | Channel / Format | Output |
|---|---|---|---|---|
| **H-Block Sync** | Every **6 hours** (`06:00`, `12:00`, `18:00`, `00:00 IST`) | 10 min | Team voice call / WhatsApp | Unblockers, `openapi.yaml` contract drift check, cut-list trigger check |
| **Async Status Ping** | On every PR / milestone merge | 1 line | Shared chat thread | `[RS-xxx] green + commit SHA + screenshot` |
| **Integration Gate (`H30`, `H46`, `H60`)** | Once per gate | 20 min | Live screen share (Wi-Fi OFF check!) | Verified end-to-end offline clickthrough |
| **Code Freeze Sign-Off (`H72`)** | `26 Dec 00:00 IST` | 15 min | All 3 members | Branch locked; only docs/video/packaging edits allowed |
| **Post-Shortlist Pilot Standup** *(Jan 2027+)* | Weekly (Mon) + DRSC weekly | 30 min | Meet + shared tracker | Pilot KPIs (`ACK`, `eDAR` `<24h/48h`, `CT:DOWN` logs) |

---

## 4. Decision-Making & Escalation Process

1. **Contract-First Autonomy:** Inside their owned folder (`services/api/`, `services/routing/`+`sim/`, `apps/`), each owner decides implementation details unilaterally — *as long as `packages/schemas/` and `api/openapi.yaml` remain intact*.
2. **Breaking Contract Changes:** Require explicit 3-person chat ACK before merging after `H4` (protects parallel progress).
3. **Scope / Cut-List Conflicts:** Apply **Munger Survival Cut List** (`HACKATHON_PLAN.md` §6) by default — **Rishabh Shah (Lead)** holds tie-breaker authority solely to protect the `26 Dec 21:00 IST` upload target and **never-cut** CoERS rubric items (`F-01`, `F-04`, `F-05`, `F-06`, `F-08`, `F-09`, `F-12`).
4. **Honesty Veto (Rule 02):** *Any* single member can block a slide, video caption, or README line that overstates simulated metrics as live clinical proof, hides a failure mode, or omits a `SIMULATED_SEED` tag.
5. **Post-Hackathon Pilot Advisory Escalation:** Clinical overrides go to the State Trauma Committee / CoERS; legal wording changes go to healthcare counsel (`CDSCO` / `DPDP`); district data discrepancies (e.g., Sundargarh `622/394` vs `eDAR`) go to CDMO + SP.
