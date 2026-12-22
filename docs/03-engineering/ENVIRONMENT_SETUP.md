# ENVIRONMENT_SETUP — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi (All Engineers)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [FRONTEND](FRONTEND.md) · [BACKEND](BACKEND.md) · [TESTING](TESTING.md) · [DATA_PIPELINE](../04-ai/DATA_PIPELINE.md)

---

## 1. Prerequisites

| Tool | Required Version | MVP Needed? | Notes |
|---|---|---|---|
| **Python** | `3.11+` (`3.12` recommended) | **Yes** | Matches `digipinpy`, FastAPI `0.168.x`, NumPy/SciPy |
| **Node.js** | `20 LTS` or `22 LTS` | **Yes** | Needed for Vite `8.4.5`, React `19.3.1`, Vitest, Playwright |
| **Git** | `2.40+` | **Yes** | Repo clone + hooks |
| **Docker Desktop** | Latest | Optional (v1 parity) | Only for testing PostgreSQL `16–18` + PostGIS `3.7` & OSRM locally |
| **Chromium (Playwright)** | Installed via `npx playwright install` | For E2E tests | Local browser binary |
| **Odia OS Font** | `Nirmala UI` (built-in Windows 10/11) / `Noto Sans Oriya` (macOS/Linux) | Recommended | Prevents `□□□` tofu glyphs on Odia SMS previews |

**Zero-Key Offline Proof (`Rule 03`):** You do **NOT** need Bhashini, Exotel DLT, ABDM, NIC `eDAR`, or AWS keys to run the full MVP demo, unit tests, security tamper suite, and `N=1,000` Monte Carlo benchmark.

---

## 2. Option A — Windows PowerShell Setup (Primary Dev Machine)

Open **PowerShell 7+** (or Windows PowerShell 5.1) inside your target directory:

```powershell
# 1. Verify prerequisites
python --version   # Expect 3.11.x or 3.12.x
node --version     # Expect v20.x or v22.x
git --version

# 2. Clone and enter project
git clone <REPO_URL> rahat-setu
cd rahat-setu

# 3. Copy environment template (never commit .env!)
Copy-Item .env.example .env

# 4. Create & activate Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 5. Install Python backend, codec, sim & test dependencies
python -m pip install --upgrade pip
pip install -e ".[dev]"

# 6. Verify core deterministic math (DIGIPIN + SMS bytes + SHA-256)
pytest tests/unit tests/security

# 7. Seed local SQLite database (Sundargarh + Khordha hospitals w/ source tags)
python scripts/init_db.py
python scripts/seed_hospitals.py --db data/rahat_setu.db

# 8. Install frontend dependencies & Playwright browser
npm ci
npx playwright install chromium

# 9. Run services (open 3 terminals OR run via scripts/dev.ps1)
# Terminal 1 — FastAPI API (port 8000)
uvicorn services.api.app.main:app --reload --port 8000
# Terminal 2 — Ops Console (port 5173, offline-safe corridor GeoJSON)
npm run dev --workspace=apps/web
# Terminal 3 — Field PWA (port 5174)
npm run dev --workspace=apps/field-pwa
```

---

## 3. Option B — macOS / Linux (`bash` / `zsh`) Setup

```bash
# 1. Verify prerequisites (install Noto Sans Oriya on Ubuntu if needed)
python3 --version && node --version && git --version
# Ubuntu/Debian Odia font: sudo apt-get update && sudo apt-get install -y fonts-noto-core

# 2. Clone and enter project
git clone <REPO_URL> rahat-setu
cd rahat-setu

# 3. Copy environment template
cp .env.example .env

# 4. Python venv + install
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"

# 5. Unit + crypto tamper checks
pytest tests/unit tests/security

# 6. Initialize SQLite & load seeded hospitals
python scripts/init_db.py
python scripts/seed_hospitals.py --db data/rahat_setu.db

# 7. Frontend packages & Playwright
npm ci
npx playwright install chromium

# 8. Start all 3 dev servers (in separate tabs/terminals)
uvicorn services.api.app.main:app --reload --port 8000
npm run dev --workspace=apps/web
npm run dev --workspace=apps/field-pwa
```

---

## 4. Environment Variables (`.env` — No Real Secrets in MVP)

Generate fresh local dev peppers before starting:
```bash
python -c "import secrets; print('K_SRV=' + secrets.token_hex(32)); print('K_VEL=' + secrets.token_hex(32)); print('JWT_SECRET=' + secrets.token_hex(32))"
```

| Variable | Default (MVP) | Required in Prod? | Purpose |
|---|---|---|---|
| `ENV` | `development` | Yes (`production`) | Enforces fail-fast secret check & disables Demo Scenario Switcher |
| `DATABASE_URL` | `sqlite:///./data/rahat_setu.db` | Yes (PG+PostGIS) | DB connection URI |
| `K_SRV` | random 64-hex dev string | **Yes (KMS/Secrets)** | `Mode A` SHA-256 server pepper (`R-11`) |
| `K_VEL` | random 64-hex dev string | **Yes (KMS/Secrets)** | `msisdn_hmac` key for `5/yr Rah-Veer` cap (`R-04`) |
| `JWT_SECRET` | random 64-hex dev string | **Yes (OIDC JWKS)** | Signs dev JWTs for `CAD_108`/`PMAM`/`POLICE_SI` |
| `SMS_GATEWAY_HMAC_SECRET` | dev secret | **Yes (DLT HMAC)** | Verifies `API-02` webhook signatures |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Yes | Console & PWA target API |
| `VITE_OFFLINE_DEMO` | `1` | `0` in prod | Uses bundled GeoJSON corridors & zero external tiles (`Rule 03`) |
| `BHASHINI_ENABLED` | `0` | Optional (`F-13`) | Keep `0` offline; `1` enables live Dhruva Odia ASR |
| `BHASHINI_API_KEY` | *(empty)* | Only if `ENABLED=1` | ULCA / Dhruva inference key |
| `OSRM_BASE_URL` | *(empty → local matrix)* | Optional | e.g., `http://localhost:5000` local Odisha OSRM |

---

## 5. Optional: PostgreSQL 16–18 + PostGIS 3.7 (Production Parity via Docker)

Use this to verify PostGIS `GEOGRAPHY(POINT, 4326)` DDL and `FOR UPDATE` reveal concurrency before pilot:

```bash
docker run -d --name rahat-pg \
  -e POSTGRES_USER=rahat -e POSTGRES_PASSWORD=dev_only_change_me -e POSTGRES_DB=rahat_setu \
  -p 5432:5432 postgis/postgis:17-3.5
# Or pin PostGIS 3.7.0 image once published for your arch; RDS PG 16–18 parity checked.
# Then set DATABASE_URL=postgresql+psycopg://rahat:dev_only_change_me@localhost:5432/rahat_setu
python scripts/init_db.py
```

---

## 6. Running Seed Data, Monte Carlo Sim & Verification

```bash
# Reproducible N=1,000 Monte Carlo + Rule 02 failure sweeps (JSON + PNG charts)
python -m services.sim.sim_benchmark --n 1000 --seed 20261226 --out artifacts/sim/

# Optional Odia ASR noise-WER harness (dry-run offline synthetic fixture mode)
python ai/asr_eval/eval_wer.py --mode synthetic_dry_run

# Full code quality & security verification
ruff check . && mypy services/codec services/routing && pip-audit
npm run typecheck && npm run lint && npm test
npm run build --workspace=apps/field-pwa && node scripts/check_pwa_size.mjs

# End-to-end Playwright demo check (ensure API + web + field-pwa are running)
npx playwright test tests/e2e/demo_flow.spec.ts
```

---

## 7. Quick Verification URLs

| Service | URL | Expected Check |
|---|---|---|
| API Health (`API-12`) | `http://localhost:8000/v2/health` | `{"status":"ok","mdsw_boundary":"logistics_only",...}` |
| OpenAPI 3.1 Docs | `http://localhost:8000/docs` | Lists `API-01` through `API-12` |
| Field PWA (`F-03`) | `http://localhost:5174/` | 4-icon emergency grid (Odia + EN) |
| Dispatch Race (`F-11`) | `http://localhost:5173/dispatch` | Split-screen Blind CHC vs `RAHAT-SETU` JP Hospital |
| PMAM ACK Desk (`F-06`) | `http://localhost:5173/pmam` | 1-tap `ACCEPT` + 4h pulse + `FHIR R4` modal |
| Police SI SLA (`F-09`) | `http://localhost:5173/police` | `24h/48h` clock + Attack Demo Drawer |

---

## 8. Troubleshooting Guide

| Symptom | Likely Cause | Fix |
|---|---|---|
| Windows: `Activate.ps1 cannot be loaded because running scripts is disabled` | Default PowerShell execution policy | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (no admin needed), then re-activate `.venv`. |
| `UnicodeDecodeError: 'charmap' codec can't decode byte` on Windows | Windows `cp1252` default encoding reading Odia JSON/CSV | Set `$env:PYTHONUTF8 = "1"` in PowerShell and ensure code uses `encoding="utf-8"`. |
| `digipinpy` install or import error | Missing wheel / mismatched Python version | Confirm Python `3.11+`; fall back to our bundled pure-Python Apache 2.0 `services/codec/digipin_util.py` verified against Dak Bhawan `39J-49L-L8T4`. |
| `OSError: [WinError 10048]` port `8000` / `5173` already in use | Stale server from previous run | Windows: `netstat -ano \| findstr :8000` then `taskkill /PID <pid> /F`. macOS/Linux: `lsof -ti:8000 \| xargs kill -9`. |
| Odia text displays as boxes (`□□□`) | Missing Indic font on Linux/minimal container | Install `fonts-noto-core` (Ubuntu) or `Noto Sans Oriya`; Windows 10/11 includes `Nirmala UI` natively. |
| MapLibre canvas blank in headless browser / VM | WebGL disabled or external tile URL blocked | Confirm `VITE_OFFLINE_DEMO=1` (loads local GeoJSON) — `CorridorMap.tsx` auto-falls back to inline SVG if WebGL fails. |
| `sqlite3.OperationalError: database is locked` | Multiple Uvicorn workers writing SQLite | Run Uvicorn with `--workers 1` in MVP mode (WAL enabled); use Docker PostgreSQL for multi-worker concurrency tests. |
| `BHASHINI_API_KEY` missing error | `BHASHINI_ENABLED=1` without key | Set `BHASHINI_ENABLED=0` for offline MVP — 4-tap icon fallback (`<6s`) remains active. |
| Playwright Chromium missing libs on Linux | Headless OS deps absent | Run `npx playwright install-deps chromium`. |
