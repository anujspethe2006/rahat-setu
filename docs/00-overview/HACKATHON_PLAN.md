# HACKATHON_PLAN — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [PROJECT_BRIEF](PROJECT_BRIEF.md) · [PITCH](PITCH.md) · [BACKLOG](../08-project/BACKLOG.md) · [TEAM](../08-project/TEAM.md)

---

## 1. Timeline Anchor & Clock Reconciliation

- **Start of build window:** `23 Dec 2026, 00:50 IST` *(baseline docs finalized `00:26–00:50 IST`)*
- **Hard Code Freeze (`H72`):** `26 Dec 2026, 00:00 IST` *(zero new features after freeze — docs, video, fresh-clone QA only)*
- **Target Submission Upload (`H92`):** **`26 Dec 2026, 21:00 IST`** *(3h safety buffer before midnight)*
- **Official Unstop Deadline (`H95.5`):** **`26 Dec 2026, 11:59 PM IST`** *(note: `95.5h` measures `23 Dec 00:30 → 26 Dec 23:59 IST`; **`92h`** is the effective execution window to our `21:00 IST` upload target!)*
- **Downstream Milestones:** Shortlist **28 Dec 2026** · Online Final Pitch **1st week Jan 2027** · Felicitation **9 Jan 2027** (Mayfair Sanctuary, Bhubaneswar)

---

## 2. Team Roles & Parallel Tracks (Zero Blocking After H4)

| Member | Primary Role | Owns Features (`F-xx`) | Core Repo Folders |
|---|---|---|---|
| **Rishabh Shah (Lead)** | Backend, Crypto/Security, Interop, Docs & Submission | `F-01`, `F-04`, `F-07`, `F-08`, `F-09`, `F-14` | `services/api/`, `services/codec/`, `api/openapi.yaml`, `tests/security/`, `README.md` |
| **Suraj Saggam** | Geo/`DIGIPIN`, `ETDC` Routing, Monte Carlo Sim, Data & ASR Bench | `F-02`, `F-05`, `F-12`, `F-13` *(opt.)*, `F-16` *(roadmapped)* | `services/routing/`, `services/sim/`, `data/seed/`, `ai/asr_eval/` |
| **Anuj Pethe** | Frontend Console, `<50 KB` Field PWA, Video & Pitch Deck | `F-03`, `F-06`, `F-10`, `F-11`, `F-15` | `apps/web/`, `apps/field-pwa/`, video + `deliverables/` deck |

---

## 3. Critical Path (Mermaid Dependency Graph)

```mermaid
flowchart LR
    H4["H0–H4: Contract Freeze<br/>packages/schemas + openapi.yaml<br/>20+ seeded hospitals + CoERS theme"] --> R1["Rishabh H4–H30<br/>sms_codec + commit_reveal<br/>API-01..12 + FHIR/eDAR + SLA"]
    H4 --> S1["Suraj H4–H30<br/>digipin + etdc_router<br/>N=1,000 sim + Rule 02 sweeps"]
    H4 --> A1["Anuj H4–H30<br/>field-pwa (<50KB) + Ops Views<br/>(mocked against openapi.yaml)"]
    R1 & S1 & A1 --> INT["H30–H46: Integration<br/>100% offline clickthrough<br/>Attack-Demo Drawer + 90s/180s timer"]
    INT --> QA["H46–H60: Hardening<br/>pytest security + pip-audit + E2E<br/>Lighthouse <50KB + CI green"]
    QA --> FRZ["H60–H72: CODE FREEZE<br/>8-section README + NOTICE<br/>Record 2:00 Video (20/70/30s)"]
    FRZ --> PKG["H72–H88: Fresh-Clone & Packaging<br/>Repo ZIP + Incognito Drive check<br/>Deck PDF + Idea Doc PDF"]
    PKG --> SUB["H88–H92: SUBMIT BY 21:00 IST<br/>3h buffer + confirmation screenshot"]
```

---

## 4. Hour-by-Hour Build Schedule (`92h` Effective Window)

| Block (IST) | Rishabh Shah (Lead) | Suraj Saggam | Anuj Pethe | Exit Gate (Pass/Fail) |
|---|---|---|---|---|
| **H0–H4**<br/>*23 Dec 01:00–05:00* | Init git, FastAPI `0.168.x` skeleton, `packages/schemas`, `api/openapi.yaml`, SQLite `3.46+` + PG DDL (`E-01..E-10`) | Verify `digipinpy` vs Dak Bhawan `39J-49L-L8T4`; pull Sundargarh + Khordha hospitals (OSM Overpass + public SHAS/PM-JAY list) | Scaffold `apps/web` (React `19.3.1` + Vite `8.4.5` + Tailwind `4.3.5` `@theme` CoERS palette); `Bahnschrift`/`Segoe UI`/`Consolas` tokens | `openapi.yaml` frozen; `20+` hospitals tagged `SIMULATED_SEED` |
| **H4–H14**<br/>*23 Dec 05:00–15:00* | `sms_codec.py` (`80/38/32/65/62B`), `commit_reveal.py` (`Mode A` pepper + `Mode B` salt + `msisdn_hmac` `5/yr`), `audit_chain.py`, unit tests | `etdc_router.py` (`M-01`: hard CT/ICU gate, Dec 10 transfer-ban penalty, `exp(-λΔt)` decay, NH-143/NH-16 matrix fallback) | Build `<50 KB` `apps/field-pwa` (`F-03`: 4 icons + `sms:112` URI + Commit-Reveal QR + zero-PII badge) | `pytest` green: exact byte counts, hijack rejected, Lahunipara skips CHC (`81m vs 146m`) |
| **H14–H30**<br/>*23 Dec 15:00–24 Dec 07:00* | Wire `API-01..API-12`, `fhir_edar_export.py` (`FHIR R4` + `eDAR` + `TMS 2.0`), `sla_clock.py` (`24h/48h` + `T-6h` nudge) | `sim_benchmark.py` (`F-12`: `N=1,000` fixed seed, 95% CIs, Rule 02 sweeps: `0/20/40%` stale + `-20/-40%` monsoon speed) | Ops Console Views: Split-Screen Race (`F-11`, MapLibre GL), `Arogya Mitra` 1-tap ACK (`F-06`) + 2s EMT drop-off modal (`F-10`) | CLI outputs JSON + 3 PNG charts; `GET /v2/fhir/{id}/bundle` passes schema check |
| **H30–H46**<br/>*24 Dec 07:00–23:00* | Wire UI → FastAPI; `90s` web / `180s` SMS cascade; audit-chain verify endpoint; `CERT-In` PII-redacted logging | Optional `F-13` Bhashini Odia ASR adapter + noisy WER test bench (or honest stub); cross-check OSRM vs cached matrix | Police SI `24h/48h` SLA Console (`F-09`) + Attack-Demo Drawer (hijack/replay/6th PIN) + Family Odia SMS preview (`F-15`) | End-to-end clickthrough passes **100% offline** (`Rule 03`) |
| **H46–H60**<br/>*25 Dec 00:00–14:00* | `tests/security/`, `pip-audit`, `ruff`, `.env.example`, GitHub Actions YAML passing on clean run | Re-run final Monte Carlo (`sim_runs` `E-10`); emit Rule 02 failure-table CSV/MD; verify `DIGIPIN` on 6 real Odisha coords | Bundle-size gate (`field-pwa <50 KB`), Playwright E2E demo test, Odia font (`Nirmala UI`/Noto) & WCAG AA contrast check | Fresh clone → 1 command → identical screens & charts |
| **H60–H72**<br/>*25 Dec 14:00–26 Dec 02:00* | Finalize 8-section `README.md`, `LICENSE`, `NOTICE` OSS/data credits (`Rule 01`) | Drift audit: verify **every** stat in `README`, Idea Doc, Deck & `FINANCIALS.md` matches `sim_benchmark.py` JSON + corrected costs | Record **2:00 Demo Video** (`20s/70s/30s` exact), crisp captions, verify audio + legibility on laptop & phone | **CODE FREEZE (`H72`)**; video `≤2:00`, MP4 `<150 MB` |
| **H72–H88**<br/>*26 Dec 02:00–18:00* | Clean-folder/VM fresh-clone install test; create Repo ZIP (strip `node_modules`/`.venv`/caches) | Incognito Google Drive test (**Anyone with link = Viewer**) for Repo ZIP + Demo Video MP4 | Finalize **Pitch Deck** (`.pdf` + `.pptx`, `<50 MB`, **Novelty first**) + **Idea Doc** (`.pdf` + `.docx`) w/ final URLs | Zero broken links; PDF renders crisp on mobile |
| **H88–H92**<br/>*26 Dec 18:00–21:00* | Upload & submit on **Unstop 3h early**; screenshot receipt & email confirmation | Independent verification of all 4 files/links from second device/network | Archive final bundle + draft 1-page live-Q&A cheat sheet for Jan 2027 pitch | **SUBMITTED ≥21:00 IST, 26 DEC 2026!** |

---

## 5. What Is REAL vs MOCKED in the Hackathon MVP

| Component | REAL (Working Code in Repo) | MOCKED / Simulated (Clearly Labelled) |
|---|---|---|
| **2G SMS / IVR Codec (`F-01`)** | Real Python GSM-7 encoder/decoder (`80/38/32/65/62B`), PIN stripping, local webhook simulator | Live `Exotel` / `TRAI DLT` telecom trunk (`₹5,900` + approval wait) |
| **`DIGIPIN` Geocoding (`F-02`)** | Real Apache 2.0 `INDIAPOST-gov/digipin` 4m×4m grid verified vs Dak Bhawan `39J-49L-L8T4` | Live `Android ELS` `112` tower/fused push |
| **Field PWA (`F-03`)** | Real `<50 KB` pre-cached 4-icon PWA + `sms:` URI + QR generator | Production QR sticker deployment across 200 dhabas |
| **Commit-Reveal Crypto (`F-04`)** | Real `SHA-256` (`Mode A` w/ `K_srv` + `Mode B` salt), `UNIQUE` replay lock, `5`-try lockout, `msisdn_hmac` `5/yr` cap | Live PFMS / Aadhaar / DigiLocker payout disbursement |
| **`ETDC` Router (`F-05`)** | Real capability-gated algorithm + Dec 10 transfer-ban penalty + `exp(-λΔt)` freshness decay + corridor GeoJSON | Live traffic feed & real-time hospital bed/CT IoT telemetry (`SIMULATED_SEED`!) |
| **`Arogya Mitra` Desk (`F-06`) & EMT Check (`F-10`)** | Real `90s` web / `180s` SMS cascade state machine, heartbeat TTL, turn-away DB log | Live SMS/WhatsApp push & SHAS/CGRMS `14555` escalation ticket API |
| **`FHIR R4` / `eDAR` / `TMS 2.0` (`F-08`, `F-09`)** | Real schema-validated NRCeS `FHIR R4` JSON bundle + `24h/48h` countdown + `T-6h` nudge frame | Production NIC `eDAR` & NHA `TMS 2.0` write APIs (unauthorized without MoU) |
| **Audit Chain (`F-14`)** | Real `prev_hash` SHA-256 chain + verifier endpoint (`API-10`) | AWS `ap-south-1` S3 Object Lock WORM storage (SQLite local in MVP) |
| **Monte Carlo Sim (`F-12`)** | Real seeded `N=1,000` discrete-event Python CLI + PNG charts + Rule 02 sweeps | Clinical 30-day mortality outcomes (requires live 90-day pilot!) |
| **Bhashini Odia ASR (`F-13`)** | Adapter interface + noise WER eval script (`M-02` optional) | Production Dhruva API key/billing (never blocks 4-tap path!) |

---

## 6. Munger Survival Cut List (Trigger Check at `H36` — `24 Dec 13:00 IST`)

If integration slips >4 hours behind schedule at `H36`:
1. **Cut 1st:** Live `F-13` Bhashini API call → keep clean adapter stub + honest IWSLT baseline WER (`~15–45%`) + working 4-tap icon fallback.
2. **Cut 2nd:** Live OSRM Docker container → use pre-computed verified OSM road-distance matrix JSON + cached polyline GeoJSON.
3. **Cut 3rd:** Local PostgreSQL Docker requirement → default Evaluator Quickstart to **SQLite `3.46+`**, ship PG `16–19` + PostGIS `3.7` DDL + `docker-compose.yml` for production parity.
4. **Cut 4th (optional polish):** `F-15` animated Odia SMS phone chrome → crisp static SMS preview card.
5. **NEVER CUT (Core Winning Edge):** `F-01` (`80/38/32/65/62B` codec) · `F-04` (Commit-Reveal hijack test) · `F-05` (`ETDC` transfer-ban skip) · `F-06` (`Arogya Mitra` 1-tap) · `F-08` (`FHIR R4`/`eDAR`/`TMS 2.0`) · `F-09` (`24h/48h` clock) · `F-12` (`N=1,000` sim + Rule 02 failure table).

---

## 7. Submission Checklist Mapped to CoERS Rubric (100 Marks) & Unstop

| Evaluation Criterion | Weight | Concrete Evidence Artifact | Owner | Verified? |
|---|---:|---|---|---|
| **Road safety impact** | **25%** | `N=1,000` sim JSON/PNG + NH-143 `81m vs 146m` illustrative + `Rule 02` failure sweeps + `IMPACT.md` | Suraj | `[ ]` |
| **Proof of concept** | **20%** | Repo ZIP on Drive · 60s zero-Docker quickstart (`pip` + `uvicorn` + `npm`) · `pytest` + Playwright pass (`Rule 03`) | Rishabh | `[ ]` |
| **Novelty & innovation** | **10%** | **Slide 2 Novelty-First Matrix** vs `108`, `TAEI`/`iRAD`, `RED.Health`, `GoodSAM`, generic SMS apps | Rishabh / Anuj | `[ ]` |
| **Technical soundness** | **10%** | Exact GSM-7 bytes, `K_srv` pepper, `DIGIPIN`, `FHIR R4`, `CDSCO` Jul 2026 non-MDSW, `DPDP` s.7(f), `openapi.yaml` | Rishabh | `[ ]` |
| **Problem & evidence** | **10%** | MoRTH 2025 (`50.7` Odisha), `67.7%` referral, `10 Dec 2026` SOP, `13 Feb 2026 PM-RAHAT`, `21 Apr 2025 Rah-Veer` | Suraj | `[ ]` |
| **Feasibility & pilot** | **10%** | Named Odisha deployer (**Shri N.B.S. Rajput, IAS** + NHM/SHAS + Police) · 90-day Sundargarh + Khordha plan (`Rule 04`) | Rishabh | `[ ]` |
| **Demo video (`≤2:00`)** | **10%** | Drive MP4, exact `20s` problem / `70s` live repo software / `30s` impact & failures, captions crisp | Anuj | `[ ]` |
| **Scalability & cost** | **5%** | Corrected 5-line cost (`₹3.56L` / `₹50.45L` = `₹1.68L/d`) · `0.55 lives/yr` break-even · `0.105%` EMAS Ph-II | Suraj | `[ ]` |

### Unstop & 5-Rule Final Verification Gate (`H88`)
- [ ] **Idea Submission** (`DOCX`/`PDF`): All 8 CoERS fields filled (Theme · Problem · Road Users & Place · Solution · Novelty · Impact · Evidence · Feasibility).
- [ ] **Pitch Deck** (`PDF` + `PPTX`): `≤10 slides`, `<50 MB`, **Novelty FIRST** on Slide 2, no broken fonts (`Bahnschrift`/`Segoe UI` embedded or PDF-flattened).
- [ ] **Repo ZIP on Google Drive**: Public *Anyone with link = Viewer* checked in incognito; 8-section `README.md` + `LICENSE` + `NOTICE` credits (`Rule 01`).
- [ ] **Demo Video on Google Drive**: Public link verified in incognito; duration `≤2:00` (`1:55–1:59` ideal); every screen recorded from repo.
- [ ] **5 Official Rules Checked:** Original work + credits · Honest failure modes (`Rule 02`) · Runs from repo (`Rule 03`) · Named deployer + ops (`Rule 04`) · Strictly Theme 03 emergency care (`Rule 05`).

---

## 8. Rehearsal Schedule (Video + Live Jan 2027 Final Pitch)

| Rehearsal | Timing | Focus | Exit Criterion |
|---|---|---|---|
| **R1 — Dry Clickthrough** | `H60` (`25 Dec 14:00`) | Run offline click sequence end-to-end | Zero crashes, zero console errors, `≤70s` screen section |
| **R2 — Video Cut Review** | `H70` (`26 Dec 00:00`) | Watch 2:00 export muted (captions!) & on mobile | `20s/70s/30s` exact, hashes/numbers legible at 360px width |
| **R3 — Shortlist Pitch Prep** | `29–30 Dec 2026` *(post-28 Dec shortlist)* | 3-minute Jobs script with stopwatch + handoffs | Finishes `2:50–2:58`, zero filler words |
| **R4 — Hostile Q&A Grill** | `1–2 Jan 2027` | Fire all 28 Qs from `PITCH.md` §6 (random order) | Every answer `≤25s`, exact stats, honest `SIMULATED_SEED` tags |
| **R5 — Live Tech Dress** | `T-2h` before final pitch | Test Zoom/Meet audio, screen share, offline fallback MP4 | Instant backup ready in ≤3s |
