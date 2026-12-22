# DEPLOYMENT — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [CICD](CICD.md) · [INFRASTRUCTURE](INFRASTRUCTURE.md) · [RUNBOOK](RUNBOOK.md) · [SLA](SLA.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)

---

## 1. Deployment Modes Overview

| Mode | Target | Runtime | DB | Time to Up | Purpose |
|---|---|---|---|---|---|
| **MVP Offline (Hackathon)** | Local laptop (Windows/Linux/macOS) | Python `3.12` + Uvicorn + Vite | SQLite `3.46+` | `< 3 min` | Live judging demo, video capture, offline `Rule 03` resilience |
| **MVP Optional Cloud Demo** | Render / Railway / AWS Free Tier | Single Docker container | SQLite or Neon/RDS PG | `< 10 min` | Shareable URL with synthetic `SIMULATED_SEED` data only |
| **v1 Pilot (1 District)** | AWS `ap-south-1` (`EC2 t3.small` + `RDS db.t3.small`) | Docker + systemd / Compose | PG 16 + PostGIS | `~45 min` | Sundargarh NH-143 / Khordha NH-16 90-day pilot |
| **v1/v2 State HA (30 Dist)** | AWS `ap-south-1` (ECS Fargate + Multi-AZ RDS) | Terraform + OIDC `deploy.yml` | PG 16 Multi-AZ + PostGIS | `~90 min` | Statewide Odisha launch (or NIC MeghRaj parity) |

---

## 2. Step-by-Step: MVP Offline Deployment (Hackathon)

### Prerequisites
- Python `3.11+` (`3.12` recommended), Node.js `22+`, Git.
- Zero internet required once dependencies are installed.

### Steps
```bash
# 1. Clone & enter repo
git clone <repo-url> rahat-setu && cd rahat-setu

# 2. Configure local environment (synthetic seed only, no real secrets)
cp .env.example .env
# Verify: DATABASE_URL=sqlite+aiosqlite:///./rahat_dev.db
# Verify: ALLOW_MOCK_ADAPTERS=true
# Verify: MDSW_BOUNDARY=logistics_only

# 3. Backend install, migrate & seed
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/seed_hospitals.py --mode simulated   # Marks live CT/ICU as SIMULATED_SEED
uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000

# 4. Frontend ops console (new terminal)
cd apps/web && npm ci && npm run dev -- --port 5173

# 5. Pre-cached Field PWA (optional preview, F-03)
cd apps/field-pwa && npm ci && npm run build && npm run preview -- --port 4173
```

### MVP Verification Smoke Checklist
1. `GET http://127.0.0.1:8000/v2/health` returns `{"status": "ok", "mdsw_boundary": "logistics_only", "db": "ok"}`.
2. `POST /v2/sms/inbound` parses exact `38 B` `2G-TXT` frame and strips raw PIN before persistence.
3. `python services/sim/sim_benchmark.py --seed 42 --n-crashes 1000` emits JSON + PNG charts deterministically.
4. Disconnect Wi-Fi and reload `apps/web` + `apps/field-pwa` — split-screen race (`F-11`), `DIGIPIN` (`F-02`), and 4-icon trigger (`F-03`) keep working offline.

---

## 3. Step-by-Step: v1 Production Deployment (AWS `ap-south-1`)

### Pre-Flight Prerequisites (One-Time Onboarding)
1. **TRAI DLT Principal Entity:** Register entity (`₹5,900` incl. GST), approve transactional header (e.g., `RHSETU`) and ASCII GSM-7 templates (`CR`, `AK`, `SL`, family care-location SMS).
2. **Exotel Virtual Number / IVR:** Provision Odia IVR flow (`1`=2W/head, `2`=bleed, `3`=unconscious), configure webhook URL + HMAC secret + source IP allowlist.
3. **IAM / Secrets:** Provision AWS KMS CMK (`alias/rahat-setu-prod`) and populate Secrets Manager keys (`K_srv`, `K_vel`, `JWT_PRIVATE_KEY`, `JWT_PUBLIC_KEY`, `DB_URL`, `EXOTEL_TOKEN`, `DLT_HMAC_SECRET`).
4. **Data-Residency Check:** Confirm all Terraform resources target `region = "ap-south-1"` (`S3`, `RDS`, `CloudWatch`, `Secrets Manager`, `ECR`).
5. **Hospital Seed Verification:** Replace `SIMULATED_SEED` flags with CDMO/SHAS-verified GJAY empanelment & `Arogya Mitra` phone numbers (`R-09`).

### Provisioning & Deploy Sequence
```bash
# 1. Bootstrap Terraform state (one-time)
cd infra/terraform/bootstrap && terraform init && terraform apply

# 2. Provision pilot or state environment
cd ../envs/odisha-state
terraform init
terraform plan -out=tfplan
terraform apply tfplan

# 3. Verify PostGIS extension & run zero-downtime migrations
#    (Executed via one-off ECS task inside private VPC — never from laptop!)
aws ecs run-task --cluster rahat-prod --task-definition rahat-migrate:v1.0.0 \
  --network-configuration "$VPC_CONFIG"

# 4. Tag & release (triggers OIDC build -> Trivy -> Cosign sign -> Staging -> Approval -> Prod)
git tag -s v1.0.0 -m "Release v1.0.0 — Odisha pilot"
git push origin v1.0.0

# 5. Post-deploy smoke verification
curl -fsS https://api.rahatsetu.odisha.example/v2/health | jq .
# Must confirm: mdsw_boundary == "logistics_only", schema_version == head, clock_drift_ms < 50
```

---

## 4. Feature Flags

Controlled via environment config (MVP) and AWS AppConfig / DB `feature_flags` table (v1, instant toggle without redeploy):

| Flag | Default (MVP) | Default (v1 Pilot) | Purpose | Fallback When `false` |
|---|---|---|---|---|
| `FF_BHASHINI_ASR` | `false` (adapter opt-in) | `false` until noisy-WER eval passes | Enables `M-02` optional Odia ASR (`F-13`) | 4-tap icon PWA (`<6s`) + keypad IVR |
| `FF_MIST_NORMALIZER` | `false` | `false` | Enables `M-03` non-diagnostic text tags | Manual keypad/icon flags only |
| `FF_LIVE_EDAR_WRITE` | `false` (mock JSON) | `false` until NIC API MOU | Writes `E-07` packet directly to NIC `eDAR` | Pre-filled export JSON + manual SI click |
| `FF_LIVE_TMS_WRITE` | `false` (mock JSON) | `false` until NHA API MOU | Drafts directly into NHA `TMS 2.0` | Pre-filled draft downloadable by PMAM |
| `FF_FAMILY_SMS` | `true` (simulated) | `true` (DLT live) | Sends `F-15` Odia care-location SMS | Disabled cleanly if DLT budget hits 95% |
| `FF_NAADI_OVERLAY` | `false` | `false` (Phase 2) | `F-16` hotspot pre-positioning overlay | Hidden from UI |
| `FF_STRICT_NON_MDSW_HEADER` | `true` (locked) | `true` (locked) | Injects `X-MDSW-Boundary: logistics_only` & UI banner | Never disable |

---

## 5. Database Migrations (Zero-Downtime Expand-and-Contract)

We use **Alembic** (`1.14+`) with strict **expand-and-contract** discipline so live ambulances never hit a locked table or `500`:

1. **Expand (Release N):** Add new nullable columns / tables (`CREATE INDEX CONCURRENTLY`), keeping API backwards-compatible with both old and new schemas.
2. **Dual-Write & Backfill (Release N+1):** Application writes new + old columns; background batch backfills historical rows in chunks of `5,000` (throttled `< 10%` CPU).
3. **Read Switch (Release N+2):** Switch reads to new column/table once backfill hits `100%` and parity check passes.
4. **Contract (Release N+3):** Drop legacy columns only after one full release cycle (`≥ 7 days` in prod) with zero rollback risk.

- **Prohibited during active operations:** `ALTER TABLE incidents ... DROP COLUMN`, un-indexed `NOT NULL` rewrites on large tables, or `LOCK TABLE` migrations.

---

## 6. Release Process & Blue/Green Cutover

- **Versioning:** Semantic Versioning (`MAJOR.MINOR.PATCH`). Wire-frame format stays pinned to `RS2` (`v2`) unless backwards-incompatible SMS change requires `RS3` parallel parser.
- **Blue/Green ECS Deployment:**
  1. New task revision (`Green`) boots alongside `Blue` (`100%` healthy).
  2. ALB target group runs `/v2/health` readiness probes (`interval=10s`, `healthy_threshold=3`).
  3. Traffic shifts `10% → 50% → 100%` over `10 minutes`, watching 5xx rate (`< 0.5%`), `API-03` ETDC p95 (`< 300 ms`), and `API-04` ACK success.
  4. `Blue` stays warm for `30 minutes` for sub-2-minute instant rollback, then drains cleanly (`deregistration_delay=30s`).
- **Maintenance Windows:** Never during peak road-crash windows (`18:00–02:00 IST` or festival weekends). Prefer `03:00–04:00 IST` Tuesday/Wednesday only when schema requires it; standard deploys are **zero-downtime**.
