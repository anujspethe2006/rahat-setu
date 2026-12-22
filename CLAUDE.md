# CLAUDE.md — AI Coding Agent Instructions for RAHAT-SETU v2.1

## Project Summary
**RAHAT-SETU v2.1** (Team Savyasachi — Rishabh Shah [Lead], Suraj Saggam, Anuj Pethe) is a non-diagnostic emergency trauma-routing & `PM-RAHAT` `24h/48h eDAR` SLA bridge for **Theme 03 — Road Safety Innovation Challenge & Hackathon 2027** (IIT Madras CoERS × PanIIT Odisha). Deadline: **26 Dec 2026, 23:59 IST**.

## Key Commands
- Backend dev: `uvicorn services.api.app.main:app --reload --port 8000`
- Frontend dev: `cd apps/web && npm run dev`
- Unit + security tests: `pytest tests/unit tests/security -v`
- Lint: `ruff check services tests && cd apps/web && npm run lint`
- Monte Carlo sim: `python -m services.sim.sim_benchmark --crashes 1000 --seed 20261223`
- Build PWA: `cd apps/field-pwa && npm run build` (keep total precache `<50 KB` gzipped!)

## Architecture in 10 Lines
1. Dual ingress: 2G missed-call/Odia IVR/`38B` SMS (`API-02`) + pre-cached `<50 KB` 4-icon PWA (`API-01`).
2. Gateway strips raw 6-digit PIN immediately and computes peppered `SHA-256(K_srv || MSISDN || geo || ts || PIN_6)`.
3. `msisdn_hmac = HMAC(K_vel, MSISDN)` enforces `Rah-Veer` `5×/yr` cap without storing plaintext phone numbers.
4. `DIGIPIN` (`INDIAPOST-gov/digipin`, Apache 2.0) encodes 4m×4m coordinates (`2M2-KC6-K2TM`).
5. `etdc_router.py` (`M-01`) applies a hard CT/ICU gate and `10 Dec 2026` secondary-transfer penalty (non-ML, outside `CDSCO` MDSW!).
6. 4h TTL freshness decay (`exp(-λΔt)`) flags stale hospital capacity and triggers 10s voice confirm.
7. Existing 24×7 `Arogya Mitra` desk ACKs via `90s` web / `180s` SMS cascade (`API-04`); zero new ER-nurse clicks.
8. Zero biometrics at arrival (`Temp-UUID → ABHA`); single-use atomic PIN reveal (`reveal_tries ≤ 5`, `API-06`).
9. Exports NRCeS `FHIR R4` + `eDAR` + `TMS 2.0` JSON (`API-09`) and starts live `24h/48h` police SLA clock (`API-08`).
10. Hash-chained `audit_events` (`API-10`) provides tamper-evident 180-day `CERT-In` logs.

## Do / Don't & Security Rules
- **DO** preserve all IDs (`F-01..F-18`, `E-01..E-10`, `API-01..API-12`, `M-01..M-03`, `R-01..R-12`) from [docs/00-overview/PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md).
- **DO** keep all phrasing strictly **non-diagnostic / logistics-only** (`CDSCO/MD/GD/MDSW/01/2026`).
- **DON'T** log raw PINs, plaintext MSISDNs, Aadhaar numbers, or secrets in code/logs/tests.
- **DON'T** fabricate real-world patient mortality claims or live hospital uptime — tag synthetic data `SIMULATED_SEED`.
- **DON'T** exceed `160` GSM-7 ASCII bytes in SMS frames (`80/38/32/65/62 B`); keep Odia in IVR audio or Unicode DLT alerts only.
- **Key Docs:** [MAP.md](MAP.md) · [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) · [API_SPEC.md](docs/03-engineering/API_SPEC.md) · [THREAT_MODEL.md](docs/06-security-compliance/THREAT_MODEL.md) · [TESTING.md](docs/03-engineering/TESTING.md)
