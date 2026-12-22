# FEATURES — Master Feature Matrix & Flags (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](PRD.md) · [USER_STORIES](USER_STORIES.md) · [ROADMAP](ROADMAP.md) · [DEPLOYMENT](../05-ops/DEPLOYMENT.md)

All 18 feature IDs (`F-01`–`F-18`) match [PROJECT_BRIEF.md](../00-overview/PROJECT_BRIEF.md) verbatim.

---

## 1. Feature Matrix (`F-01`..`F-18`)

| ID | Feature | Personas | MoSCoW | MVP (Hackathon 95.5h) | v1 (90-Day Pilot) | Primary APIs / Entities / Models | Dependencies | Owner |
|---|---|---|---|---|---|---|---|---|
| **F-01** | 2G Missed-Call / Odia IVR / ASCII `<160B` SMS Ingress (`RS2`) | `P-01`, `P-03` | **Must** | Yes (real codec + local simulator) | Exotel DLT + `112` trunk | `API-01`, `API-02` · `E-01`, `E-08` | `F-02`, `F-04` | Rishabh |
| **F-02** | `DIGIPIN` 4m×4m Encoder/Decoder (Apache 2.0) | `P-01`, `P-03`, `P-06` | **Must** | Yes (real spec v1) | Same + `Android ELS` (`112`) | `API-01`, `API-02` · `E-01` | None | Suraj |
| **F-03** | Pre-Cached `<50 KB` 4-Icon Field PWA (repeat `Rakshak`/EMT) | `P-01` (dhaba), `P-03` | **Must** | Yes (local offline PWA) | QR stickers at 200 dhabas/tolls | `API-01` · `E-01` | `F-01`, `F-02` | Anuj |
| **F-04** | Dual-Mode `SHA-256` Commit-Reveal `Rah-Veer` Receipt + `5/yr` Cap | `P-01`, `P-04`, `P-06` | **Must** | Yes (real crypto + tamper suite) | State portal + DigiLocker/PFMS | `API-01`, `API-06` · `E-01`, `E-05`, `E-04` | `F-01` | Rishabh |
| **F-05** | Capability-Gated `ETDC` Trauma Router + Dec 2026 Transfer-Ban Guardrail | `P-02`, `P-03`, `P-05` | **Must** | Yes (real algo, seeded NH-143/16) | Live OSRM + traffic feed | `API-03`, `API-11` · `E-02`, `E-03` · `M-01` | `E-02` seed | Suraj |
| **F-06** | `Arogya Mitra` (PMAM) 1-Tap ACK (`90s` web / `180s` SMS) + 4h TTL Heartbeat | `P-04`, `P-03` | **Must** | Yes (Desk UI + freshness decay) | Live SMS/WhatsApp + 10s IVR | `API-04`, `API-05` · `E-02`, `E-03`, `E-04` | `F-05` | Anuj |
| **F-07** | Zero-Biometric Arrival + `Temp-UUID → ABHA` Admission Record | `P-02`, `P-04` | **Must** | Yes (DB + API + UI badge) | ABDM HFR/ABHA sandbox/prod | `API-01`, `API-09` · `E-01`, `E-07` | `F-06` | Rishabh |
| **F-08** | Pre-Filled `FHIR R4` + `eDAR` + `TMS 2.0` Draft Export | `P-04`, `P-05`, `P-06` | **Must** | Yes (schema-validated JSON) | Authorized NIC/NHA API write | `API-09` · `E-01`, `E-02`, `E-07` | `F-02`, `F-07` | Rishabh |
| **F-09** | Live `24h/48h eDAR` Police-Auth SLA Countdown + `T-6h` SMS Nudge | `P-06`, `P-04`, `P-02` | **Must** | Yes (SI Dashboard + timer) | Real PS SSO + DLT SMS (`SL`) | `API-08` · `E-01`, `E-07`, `E-08` | `F-08` | Rishabh |
| **F-10** | 2-Second Paramedic Drop-Off Check + `CT:DOWN` Audit Log | `P-03`, `P-04`, `P-05` | **Should** | Yes (modal + decline log) | SHAS / CGRMS `14555` auto-report | `API-07` · `E-06`, `E-02`, `E-04` | `F-06` | Anuj |
| **F-11** | Split-Screen Dispatch Race (`Blind Nearest` vs `RAHAT-SETU`) | Judges, `P-03`, Policy | **Must** | Yes (live offline MapLibre race) | Historical playback analytics | `API-03`, `API-11` · `E-02`, `E-03` | `F-05` | Anuj |
| **F-12** | `N=1,000` Discrete-Event Monte Carlo & Rule 02 Failure Sweeps | Judges, NHM, CoERS | **Must** | Yes (CLI + PNG charts + JSON) | Quarterly NHM audit report | `E-10` · `M-01` | `F-05` | Suraj |
| **F-13** | Optional Bhashini Odia ASR Adapter + 4-Tap Icon Fallback | `P-01`, `P-03` | **Could** | Optional (first cut if >H72) | Production Dhruva WSS/REST | `M-02`, `M-03` | `F-03` | Suraj |
| **F-14** | Tamper-Evident Hash-Chained Audit Timeline (`CERT-In` 180d) | Auditors, `P-06`, NHM | **Must** | Yes (SQLite/PG chain verifier) | WORM S3 Object Lock `ap-south-1` | `API-10` · `E-04` | `F-01`, `F-04` | Rishabh |
| **F-15** | Family Odia SMS Care-Location Card | `P-02` | **Should** | Yes (simulated SMS preview card) | Live DLT transactional header | `E-08` | `F-06` | Anuj |
| **F-16** | `NAADI-108` Pre-Positioning Hotspot Overlay (black-spot staging) | `P-03`, EMAS Ops | **Could (v2)** | No (roadmapped) | Phase-2 pilot module (`v2`) | Planned `E-01` aggregates | 90d live data | Suraj |
| **F-17** | `Bipad Bandhu` + `Project Rakshak` Volunteer Alert Ring | `P-01` (vol), `P-02` | **Won't (MVP)** | No (documented seam) | Phase-2 (`v2`) | Planned webhook seam | `F-01`, MoU | — |
| **F-18** | `BIPAD-MESH` 865 MHz LoRa Dead-Zone Milepost | `P-01`, `P-02` | **Won't (MVP)** | No (failure-mode roadmap) | Koraput/Koida forest corridors (`v2`) | Planned LoRa gateway | HW grant | — |

---

## 2. Feature Flags & Runtime Controls

All flags live in `.env` (MVP) and AWS SSM Parameter Store / config table (`v1`), default-safe for offline hackathon demos and strict regulatory compliance.

| Flag | Type | MVP Default | v1 Pilot Default | Purpose |
|---|---|---|---|---|
| `FF_SIMULATED_SEED_BADGE` | bool | `true` *(locked)* | `false` *(after CDMO verification)* | Forces visible `SIMULATED_SEED` ribbon on hospital CT/ICU counts (`Rule 02`, `R-09`). |
| `FF_SMS_LIVE_GATEWAY` | bool | `false` | `true` | Switches `API-02` outbound `AK`/`SL`/family frames between local preview (`false`) and Exotel DLT (`true`). |
| `FF_BHASHINI_ASR_ENABLED` | bool | `false` *(opt-in)* | `true` *(online only)* | Enables `M-02` Odia ASR; if `false` or timeout `>3s`, serves 4-tap icon UI (`F-03`, `R-06`). |
| `FF_OSRM_LIVE_ROUTING` | bool | `false` | `true` | Switches `F-05` between bundled corridor matrix (`false`, offline-safe) and live OSRM container (`true`). |
| `FF_TRANSFER_BAN_PENALTY_MIN` | int | `45` | `45` *(CDMO-tunable)* | Base private-ambulance wait added to `T_2nd_xfer` encoding Odisha's 10 Dec 2026 `108` SOP. |
| `FF_PULSE_TTL_HOURS` | int | `4` | `4` | Stale-heartbeat decay cutoff (`R-01`). |
| `FF_RAHVEER_ANNUAL_CAP` | int | `5` | `5` | Annual `msisdn_hmac` claim cap (`Rah-Veer` 21 Apr 2025 mandate, `R-04`). |
| `FF_EDAR_LIVE_WRITE` | bool | `false` *(mock)* | `false` → `true` post-NIC approval | Gates writes to production NIC `eDAR` / NHA `TMS 2.0` (`F-08`). |
| `FF_FAMILY_SMS_ENABLED` | bool | `true` *(preview)* | `true` *(DLT)* | Enables `F-15` care-location card generation. |
| `FF_AUDIT_WORM_SINK` | bool | `false` | `true` | Mirrors `E-04` hash chain to `ap-south-1` S3 Object Lock (`CERT-In` 180d). |

---

## 3. Cut-Order & Scope Protection (`R-12`)

If hackathon schedule slips past **H60 (25 Dec 2026 12:30 IST)**:
1. **Cut #1:** `F-13` (Bhashini live ASR hook — keep WER fixture doc & 4-tap fallback!).
2. **Cut #2:** `F-16` (`NAADI-108` overlay — already roadmap-only).
3. **Cut #3:** `F-15` (render static Odia/EN/HI preview card instead of dynamic editor).
4. **Never Cut:** `F-01` (codecs), `F-02` (`DIGIPIN`), `F-04` (Commit-Reveal tamper proof), `F-05` (`ETDC` transfer-ban router), `F-06` (PMAM ACK), `F-07`/`F-08`/`F-09` (zero-biometric `FHIR R4` + `24h/48h` SLA), `F-11` (Race demo), `F-12` (Monte Carlo), `F-14` (Audit chain).
