# BACKLOG — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [HACKATHON_PLAN](../00-overview/HACKATHON_PLAN.md) · [TEAM](TEAM.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [FEATURES](../01-product/FEATURES.md)

> **Usage:** Each ticket below is **ready to paste directly into GitHub Issues** (Title, Labels, Estimate, Owner, Hour Block, Acceptance Criteria). Labels: `epic:*`, `mvp`, `v1`, `v2`, `cut-first`, `never-cut`, `owner:rishabh|suraj|anuj`.

---

## Epic 0 — Foundation & Contract Freeze (`H0–H4`)

### `[RS-001]` Repo Scaffold, `openapi.yaml` & Shared Schemas Freeze
- **Labels:** `epic:foundation`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H0–H4` · **Est:** `M (3h)`
- **Description:** Initialize FastAPI `0.168.x` skeleton (`services/api/`), SQLite `3.46+` + PostgreSQL `16–19`/PostGIS `3.7` DDL covering `E-01..E-10`, `packages/schemas/`, and freeze `api/openapi.yaml` (`API-01..API-12`).
- **Acceptance Criteria:**
  - `uvicorn services.api.app.main:app` starts locally with zero Docker.
  - `GET /v2/health` (`API-12`) returns `{"status":"ok","mdsw_boundary":"logistics_only"}`.
  - Schema validates cleanly via OpenAPI 3.1 validator.

### `[RS-002]` Real Sundargarh + Khordha Seed Data & `DIGIPIN` Verification (`F-02`)
- **Labels:** `epic:geo`, `mvp`, `never-cut`, `owner:suraj` · **Block:** `H0–H4` · **Est:** `M (3h)`
- **Description:** Verify `digipinpy` (`INDIAPOST-gov/digipin`, Apache 2.0) against Dak Bhawan vector `39J-49L-L8T4` and Lahunipara (`2M2-KC6-K2TM`) / Rajamunda (`2M2-K39-JPPP`). Populate `data/seed/` with `20+` Sundargarh & Khordha hospitals (OSM Overpass + public SHAS/PM-JAY).
- **Acceptance Criteria:**
  - All 3 `DIGIPIN` vectors match bit-for-bit in `pytest`.
  - Every seeded hospital carries `source` and `SIMULATED_SEED` tag for live CT/ICU fields (`R-09`).

### `[RS-003]` CoERS Design System Tokens & Ops Console Scaffold
- **Labels:** `epic:ui`, `mvp`, `never-cut`, `owner:anuj` · **Block:** `H0–H4` · **Est:** `M (3h)`
- **Description:** Scaffold `apps/web` (React `19.3.1` + Vite `8.4.5` + Tailwind `4.3.5` `@theme`) using Deep Navy (`#071030`/`#1E3A8A`), Safety Amber (`#F59E0B`), Cyan (`#06B6D4`), Light Canvas (`#F8FAFC`), `Bahnschrift`/`Segoe UI`/`Consolas` typography.
- **Acceptance Criteria:**
  - `npm run dev` renders 4-view navigation shell consuming generated TS types from `packages/schemas/`.

---

## Epic 1 — 2G Ingress, Crypto & Audit Integrity (`H4–H30`)

### `[RS-101]` GSM-7 ASCII `<160B` SMS/IVR Codec (`F-01`, `API-02`)
- **Labels:** `epic:security-core`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H4–H14` · **Est:** `M (3h)`
- **Description:** Build `services/codec/sms_codec.py` implementing exact `CR` (`80B`), `2G-TXT` (`38B`), `RV-SMS` (`32B`), `AK` (`65B`), `SL` (`62B`) frames and local webhook simulator; strip raw PIN in memory immediately (`R-11`).
- **Acceptance Criteria:**
  - Unit tests assert exact byte lengths (`80/38/32/65/62B`), pure GSM-7 ASCII, and zero raw PIN leaked to logs/DB.

### `[RS-102]` Dual-Mode `SHA-256` Commit-Reveal & `5/yr` Cap (`F-04`, `E-05`, `API-01`, `API-06`)
- **Labels:** `epic:security-core`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H4–H14` · **Est:** `L (5h)`
- **Description:** Build `services/codec/commit_reveal.py` supporting `Mode A` (`K_srv || MSISDN || geo || ts || PIN_6`) + reproducible public test vector (no `K_srv`) + `Mode B` (`64b` client salt), `UNIQUE(commit_hash)`, atomic single-use reveal, `reveal_tries ≤ 5` → `LOCKED`, `(±500m, ±15m)` dedupe, and `msisdn_hmac` `5/yr` cap.
- **Acceptance Criteria:**
  - Public test vector matches `396cfedb44971d30c330a3350e23ca85d34cf09450f4d56353d7bd3efaeea92c` (`p24 = 396cfedb44971d30c330a335`).
  - Copied-hash hijack returns `403`, replay returns `409`, 6th wrong PIN returns `423 LOCKED`.

### `[RS-103]` Tamper-Evident Hash-Chained Audit Log (`F-14`, `E-04`, `API-10`)
- **Labels:** `epic:security-core`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H4–H14` · **Est:** `S (2h)`
- **Description:** Build `audit_chain.py` linking every state transition via `prev_hash` + `payload_hash` and `GET /v2/audit/{id}/timeline` verifier endpoint with PII-redacted structured logs (`CERT-In` 180d schema).
- **Acceptance Criteria:**
  - Mutating any single DB row causes `verify_chain()` to fail at the exact `seq_id`.

---

## Epic 2 — Capability-Gated `ETDC` Routing & Simulation (`H4–H30`)

### `[RS-201]` Capability-Gated `ETDC` Router & Dec 10 Transfer-Ban Guardrail (`F-05`, `M-01`, `API-03`, `API-11`)
- **Labels:** `epic:routing`, `mvp`, `never-cut`, `owner:suraj` · **Block:** `H4–H14` · **Est:** `L (5h)`
- **Description:** Build `services/routing/etdc_router.py` computing `ETDC(h) = T_drive + T_queue + T_2nd_xfer + T_admin`, hard-gating `(U1 | B1 | M2+H0)` on `has_ct_24x7` + `trauma_team`, applying `exp(-λΔt)` freshness decay past 4h TTL, explicit paramedic stabilisation-override flag, and deterministic offline NH-143/NH-16 matrix fallback.
- **Acceptance Criteria:**
  - NH-143 Lahunipara worked seed skips `CHC Lahunipara` (`146m`) and picks `JP Hospital Rourkela` (`81m`, `-65m` delta).
  - Stale `>4h` pulse triggers `needs_voice_confirm=true`.

### `[RS-202]` `N=1,000` Discrete-Event Monte Carlo & Rule 02 Sweeps (`F-12`, `E-10`)
- **Labels:** `epic:sim`, `mvp`, `never-cut`, `owner:suraj` · **Block:** `H14–H30` · **Est:** `L (6h)`
- **Description:** Build `services/sim/sim_benchmark.py` with fixed RNG seed comparing Blind Nearest vs `RAHAT-SETU ETDC` across `N=1,000` crashes; sweep `0/20/40%` stale rates and `-20/-40%` monsoon speed multipliers. Export JSON, CSV Rule 02 table, and 3 crisp Matplotlib PNG charts (`95%` CIs).
- **Acceptance Criteria:**
  - Single CLI command reproduces byte-identical JSON metrics + 3 PNG charts labelled `SIMULATED_SEED`.

### `[RS-203]` Optional Bhashini Odia ASR Adapter & Noise WER Bench (`F-13`, `M-02`, `M-03`)
- **Labels:** `epic:ai`, `could`, `cut-first`, `owner:suraj` · **Block:** `H30–H46` · **Est:** `M (4h)`
- **Description:** Build optional adapter for Bhashini Dhruva `IndicConformer` (`sourceLanguage: "or"`) + rule-based non-diagnostic `M/H/B/U` normalizer (`M-03`) + noisy WER eval stub noting `~15–45%` IWSLT-like Odia baseline (`R-06`).
- **Acceptance Criteria:**
  - Offline / API-error gracefully falls back to 4-tap icons in `<100ms` with zero blocker on primary flow.

---

## Epic 3 — Health/Police Interop & SLA Clocks (`H14–H46`)

### `[RS-301]` Zero-Biometric Admission & `FHIR R4` / `eDAR` / `TMS 2.0` Exporter (`F-07`, `F-08`, `E-07`, `API-09`)
- **Labels:** `epic:interop`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H14–H30` · **Est:** `M (4h)`
- **Description:** Implement `Temp-UUID → ABHA` deferred linking (`F-07`) and `fhir_edar_export.py` producing NRCeS `FHIR R4 (4.0.1)` Bundle mapped to `eDAR` & `TMS 2.0` fields (excluding `commit_hash` per `DPDP` minimisation!).
- **Acceptance Criteria:**
  - Exported JSON validates cleanly against required `Composition`/`Patient`/`Location`/`Organization`/`Provenance` keys; zero helper PII inside bundle.

### `[RS-302]` `24h/48h eDAR` SLA Clock, `T-6h` Nudge & `API-04/05/07/08` (`F-09`, `E-03`, `E-06`, `E-08`)
- **Labels:** `epic:api`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H14–H46` · **Est:** `L (5h)`
- **Description:** Complete `API-04` (`90s` web / `180s` SMS ACK cascade), `API-05` (4h shift heartbeat), `API-07` (2s paramedic drop-off verification & `CT:DOWN` turn-away log), and `API-08` (Police SI authentication before `24h/48h` expiry + `62B` `SL` `T-6h` nudge frame).
- **Acceptance Criteria:**
  - Un-ACKed primary offer cascades automatically to Backup #2 after simulated timeout; `API-08` transitions `edar_status` to `AUTHENTICATED` and logs audit event.

---

## Epic 4 — Frontend Views, `<50 KB` Field PWA & Demo Assets (`H4–H72`)

### `[RS-401]` `<50 KB` Pre-Cached 4-Icon Field PWA (`F-03`)
- **Labels:** `epic:ui`, `mvp`, `never-cut`, `owner:anuj` · **Block:** `H4–H14` · **Est:** `M (4h)`
- **Description:** Build `apps/field-pwa/` offline shell for repeat `Rakshak` volunteers & `108` crews: 4 visual icon cards (`2W/Head`, `Bleed`, `Unconscious`, `2G SMS`), `sms:112` URI generator, Commit-Reveal QR display, zero-PII badge, Odia labels (`Nirmala UI`/Noto).
- **Acceptance Criteria:**
  - Production gzipped bundle **`<50 KB`**; works offline in browser DevTools `Offline` mode; 4 taps complete in `<6s`.

### `[RS-402]` Split-Screen Dispatch Race & `Arogya Mitra` Desk (`F-06`, `F-10`, `F-11`, `F-15`)
- **Labels:** `epic:ui`, `mvp`, `never-cut`, `owner:anuj` · **Block:** `H14–H30` · **Est:** `L (8h)`
- **Description:** Build MapLibre GL (with built-in SVG corridor fallback!) split-screen race (`Blind Nearest 146m` vs `RAHAT-SETU 81m`), `Arogya Mitra` 1-tap `ACCEPT`/`DECLINE` desk with live `90s` SLA bar, 2s paramedic drop-off modal (`F-10`), and Family Odia SMS preview card (`F-15`).
- **Acceptance Criteria:**
  - Renders smoothly offline with zero external tile CDN requests; `SIMULATED_SEED` badge visible on bed/CT counts.

### `[RS-403]` Police SI `24h/48h` SLA Console & Attack-Demo Drawer (`F-09`, `F-04`, `F-14`)
- **Labels:** `epic:ui`, `mvp`, `never-cut`, `owner:anuj` · **Block:** `H30–H46` · **Est:** `L (6h)`
- **Description:** Build SI dashboard showing live `RED 48h` / `AMBER 24h` countdown, pre-filled `DIGIPIN` / `TMS 2.0` row, 1-click `Authenticate`, and interactive **Attack-Demo Drawer** (Hijack → `403`, Replay → `409`, 6th PIN → `423`, True Reveal → `200`, Audit Chain Verifier).
- **Acceptance Criteria:**
  - Full demo click sequence passes offline in `≤70s` matching `PITCH.md` §5.

---

## Epic 5 — Hardening, Video, Deck & Submission (`H46–H92`)

### `[RS-501]` Security Suite, CI Workflow & Fresh-Clone QA
- **Labels:** `epic:qa`, `mvp`, `never-cut`, `owner:rishabh` · **Block:** `H46–H60` · **Est:** `M (4h)`
- **Description:** Add `tests/security/`, `pip-audit`, `ruff`, `.env.example`, GitHub Actions YAML, 8-section `README.md`, `LICENSE`, `NOTICE`, and run fresh-clone verification in clean folder.
- **Acceptance Criteria:** `pytest` + `vitest` + CI checks green; fresh clone boots in `<60s`.

### `[RS-502]` Drift Audit, `2:00` Video, `10-Slide` Deck, `8-Field` Idea Doc & Unstop Submit
- **Labels:** `epic:submit`, `mvp`, `never-cut`, `owner:anuj` · **Block:** `H60–H92` · **Est:** `L (8h)`
- **Description:** Cross-check every metric against `sim_benchmark.py` JSON + corrected costs (Suraj); record `20s/70s/30s` MP4 `<150 MB` & export `≤10-slide` Novelty-first Deck `<50 MB` (Anuj); incognito Drive checks & upload to Unstop by **`21:00 IST, 26 Dec 2026`** (Rishabh).
- **Acceptance Criteria:** All 4 deliverables live & verified; confirmation receipt archived.

---

## Epic 6 — Post-Hackathon v1 Pilot & v2 Roadmap (Do NOT Build Before 26 Dec!)

| ID | Feature | Target | Owner (Pilot) | Summary |
|---|---|---|---|---|
| `[RS-601]` | Real `Exotel` + `TRAI DLT` PE & `Android ELS` (`112`) | `v1` (90d Pilot) | Rishabh | Live telecom trunk, PE `₹5,900`, `112` fused GPS hook |
| `[RS-602]` | Live `OSRM` Traffic + `CDMO/eDAR` Reconciliation | `v1` (90d Pilot) | Suraj | Replace `SIMULATED_SEED` with verified Sundargarh/Khordha beds + reconcile `2025` `622/394` vs `eDAR` |
| `[RS-603]` | Authorized `ABDM HFR`/`ABHA`, `NIC eDAR`, `NHA TMS 2.0`, `PFMS` | `v1` (90d Pilot) | Rishabh | Production Govt MoU API adapters + `S3 Object Lock` WORM |
| `[RS-604]` | `F-16` `NAADI-108` Pre-Positioning Black-Spot Overlay | `v2` (Month 6+) | Suraj | Mining-shift / festival ambulance staging heatmap |
| `[RS-605]` | `F-17` `Bipad Bandhu` + `Project Rakshak` Alert Ring | `v2` (Month 6+) | Anuj | Trained-volunteer first-responder SMS radius ring |
| `[RS-606]` | `F-18` `BIPAD-MESH` 865 MHz LoRa Dead-Zone Milepost | `v2` (Year 2+) | Hardware Partner | Solar mileposts for Koraput/Koida zero-cellular corridors |
