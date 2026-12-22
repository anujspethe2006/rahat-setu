# CICD — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead / DevSecOps)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [INFRASTRUCTURE](INFRASTRUCTURE.md) · [DEPLOYMENT](DEPLOYMENT.md) · [SECURITY_ARCHITECTURE](../06-security-compliance/SECURITY_ARCHITECTURE.md) · [MEDICAL_DEVICE](../06-security-compliance/MEDICAL_DEVICE.md)

---

## 1. Philosophy & MVP vs Production Boundary

- **MVP (Hackathon, 95.5h):** Every push/PR runs automated linting, codec byte-count tests (`80/38/32/65/62 B`), `DIGIPIN` vector check (`39J-49L-L8T4`), `SHA-256` Commit-Reveal tamper suite (`F-04`), SQLite + PostGIS integration, `<50 KB` Field PWA gzip budget (`F-03`), `M-01`/`F-12` Monte Carlo reproducibility smoke, non-MDSW wording guardrail (`R-05`), and full security + CycloneDX SBOM scans. Deployments stay local/offline-safe (`Rule 03`).
- **v1 (90-Day Pilot & State Production):** Adds OIDC-authenticated deployment workflow (`deploy.yml`) targeting AWS Mumbai (`ap-south-1`) ECS Fargate + RDS PostgreSQL 16/PostGIS with manual approval gates, signed container images (Cosign), canary traffic shifts, and S3 Object Lock SBOM archival (`180d` CERT-In alignment).

---

## 2. Pipeline Architecture

```mermaid
flowchart LR
  PR["Push / PR to main or develop"] --> L["1. Lint & Typecheck<br/>Ruff · mypy · OpenAPI 3.1"]
  PR --> S["2. Security & SBOM<br/>Gitleaks · Bandit · pip-audit<br/>npm audit · CodeQL · Trivy"]
  PR --> G["3. Policy Guardrails<br/>Non-MDSW Copy (R-05)<br/>Raw-PIN Log Check (R-11)"]

  L --> T1["4a. Pytest (SQLite MVP)<br/>cov >= 75%"]
  L --> T2["4b. Pytest (PostGIS 16-3.5)<br/>alembic + integration"]
  L --> SIM["4c. Sim Smoke (F-12)<br/>seed=42, N=200"]
  L --> WEB["4d. Web & PWA Build<br/>F-03 <= 50 KB gz"]

  T1 --> D["5. Docker Buildx<br/>Compose & Image Verify"]
  WEB --> D
  S --> SBOM["CycloneDX SBOM Artifact"]

  D --> STG["6. Staging (ap-south-1)<br/>v1 Auto-Deploy"]
  STG --> GATE{"Manual Approval<br/>+ Smoke Pass?"}
  GATE -->|Approved| PROD["7. Prod (ap-south-1)<br/>Blue/Green ECS Deploy"]
  GATE -->|Fail / Rollback| RB["Instant Task-Def Revert"]
```

---

## 3. Pipeline Stages & Quality Gates

| Stage | Workflow | Tooling | Blocking Gate | Mapped IDs |
|---|---|---|---|---|
| **1. Lint & Schema** | `ci.yml` | `ruff 0.8`, `mypy 1.13`, `openapi-spec-validator 0.7` | Zero syntax/format/OpenAPI 3.1 errors | `API-01..API-12` |
| **2a. Unit / Security (SQLite)** | `ci.yml` | `pytest 8`, `pytest-cov`, `httpx` | All pass, coverage `≥ 75%` on `services/` | `F-01`, `F-02`, `F-04`, `F-05`, `F-14` |
| **2b. Integration (PostGIS)** | `ci.yml` | `postgis/postgis:16-3.5`, `alembic 1.14` | `PostGIS_Version()` OK, migrations clean, tests pass | `E-01..E-10` |
| **3. Eval / Sim Smoke** | `ci.yml` | `numpy`, `scipy`, `sim_benchmark.py` | Deterministic `seed=42` exits `0` with JSON output | `F-12`, `M-01` |
| **4. Frontend & PWA Budget** | `ci.yml` | `Node 22`, `Vite 8.4.5`, `Vitest`, `gzip` | Build succeeds; `apps/field-pwa` gzip shell `≤ 51,200 B` | `F-03`, `F-06`, `F-11` |
| **5. Container Verify** | `ci.yml` | `docker/setup-buildx-action@v3` | `docker compose config -q` + image builds clean | `INFRASTRUCTURE` |
| **6. Policy Guardrails** | `ci.yml` + `security.yml` | Custom regex gates | Zero prohibited MDSW diagnostic strings; zero raw-PIN logs | `R-05`, `R-11` |
| **7. Security & SBOM** | `security.yml` | `Gitleaks v2`, `Bandit`, `pip-audit`, `npm audit`, `CodeQL v3`, `Trivy 0.29` | Zero secrets; zero `HIGH`/`CRITICAL` fixable CVEs; CycloneDX JSON uploaded | `OWASP A03:2025`, `CDSCO` SBOM |
| **8. Deploy & Rollback** | `deploy.yml` *(v1)* | AWS OIDC + ECS Fargate + CloudFront | Smoke `/v2/health` (`mdsw_boundary: logistics_only`) | `API-12`, `SLA` |

> **Incremental Build Note:** Both committed workflows check whether source directories contain code before invoking heavy runners (e.g., `find services -name '*.py'`). That keeps CI green on the initial skeleton repo while automatically enforcing strict gates the instant each module lands.

---

## 4. Real GitHub Actions Workflows (On Disk)

The runnable files live at [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) and [`.github/workflows/security.yml`](../../.github/workflows/security.yml). They are reproduced inline below.

### 4.1 `.github/workflows/ci.yml`

```yaml
# RAHAT-SETU v2.1 — Primary CI Pipeline
# Validates Python (FastAPI, DIGIPIN, SMS codec, ETDC router, Commit-Reveal, Sim),
# React/TypeScript (3-view Console + <50 KB Field PWA), OpenAPI schema, and E2E demo flow.
# Note: Works gracefully during incremental build-out via guarded path checks once scaffolded.

name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]
  workflow_dispatch:

concurrency:
  group: ci-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

permissions:
  contents: read
  checks: write

env:
  PYTHON_VERSION: "3.12"
  NODE_VERSION: "22"
  PWA_MAX_GZIP_BYTES: "51200" # 50 KB hard budget (F-03)

jobs:
  python-lint:
    name: Python Lint & Typecheck
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python ${{ env.PYTHON_VERSION }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: pip

      - name: Install lint tooling
        run: |
          python -m pip install --upgrade pip
          pip install ruff==0.8.* mypy==1.13.* pyyaml==6.0.* openapi-spec-validator==0.7.*

      - name: Run Ruff lint & format check
        run: |
          TARGETS=""
          for d in services ai scripts tests; do
            if find "$d" -name '*.py' 2>/dev/null | grep -q .; then
              TARGETS="$TARGETS $d"
            fi
          done
          if [ -n "$TARGETS" ]; then
            ruff check $TARGETS
            ruff format --check $TARGETS
          else
            echo "::notice::No Python source files found yet; skipping Ruff."
          fi

      - name: Run mypy on backend services
        run: |
          TARGETS=""
          for d in services/api/app services/codec services/routing; do
            if find "$d" -name '*.py' 2>/dev/null | grep -q .; then
              TARGETS="$TARGETS $d"
            fi
          done
          if [ -n "$TARGETS" ]; then
            mypy --ignore-missing-imports --no-error-summary $TARGETS
          else
            echo "::notice::No typed service files found yet; skipping mypy."
          fi

      - name: Validate OpenAPI 3.1 schema (if present)
        run: |
          if [ -f "api/openapi.yaml" ]; then
            python -c "import yaml; from openapi_spec_validator import validate; spec = yaml.safe_load(open('api/openapi.yaml', encoding='utf-8')); validate(spec); print('OpenAPI valid:', spec.get('info', {}).get('version'))"
          else
            echo "::notice::api/openapi.yaml not generated yet; skipping validation."
          fi

  python-test-sqlite:
    name: Python Tests (SQLite MVP)
    runs-on: ubuntu-latest
    timeout-minutes: 15
    env:
      DATABASE_URL: "sqlite+aiosqlite:///./test_rahat_setu.db"
      RAHAT_ENV: "ci"
      RAHAT_PEPPER_K_SRV: "ci-ephemeral-pepper-not-for-prod-0001"
      RAHAT_HMAC_K_VEL: "ci-ephemeral-hmac-key-not-for-prod-0001"
      RAHAT_JWT_SECRET: "ci-ephemeral-jwt-secret-not-for-prod-0001"
      MDSW_BOUNDARY: "logistics_only"
      ALLOW_MOCK_ADAPTERS: "true"
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python ${{ env.PYTHON_VERSION }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: pip

      - name: Install Python dependencies
        run: |
          python -m pip install --upgrade pip
          if [ -f "requirements.txt" ]; then
            pip install -r requirements.txt
          fi
          if [ -f "requirements-dev.txt" ]; then
            pip install -r requirements-dev.txt
          fi
          pip install pytest==8.* pytest-cov==6.* pytest-asyncio==0.24.* httpx==0.28.*

      - name: Run unit, codec, crypto & security tests
        run: |
          if find tests -name 'test_*.py' 2>/dev/null | grep -q .; then
            pytest tests/unit tests/security tests/integration \
              --cov=services \
              --cov-report=xml:coverage.xml \
              --cov-report=term-missing \
              --cov-fail-under=75 \
              -v
          else
            echo "::notice::No pytest suites found yet; skipping pytest execution."
          fi

      - name: Upload coverage artifact
        if: always() && hashFiles('coverage.xml') != ''
        uses: actions/upload-artifact@v4
        with:
          name: python-coverage-sqlite
          path: coverage.xml
          retention-days: 14

  python-test-postgis:
    name: Python Integration (PostgreSQL 16 + PostGIS)
    runs-on: ubuntu-latest
    timeout-minutes: 15
    services:
      postgres:
        image: postgis/postgis:16-3.5
        env:
          POSTGRES_USER: rahat_ci
          POSTGRES_PASSWORD: rahat_ci_password
          POSTGRES_DB: rahat_setu_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd="pg_isready -U rahat_ci -d rahat_setu_test"
          --health-interval=10s
          --health-timeout=5s
          --health-retries=5
    env:
      DATABASE_URL: "postgresql://rahat_ci:rahat_ci_password@localhost:5432/rahat_setu_test"
      RAHAT_ENV: "ci"
      RAHAT_PEPPER_K_SRV: "ci-ephemeral-pepper-not-for-prod-0001"
      RAHAT_HMAC_K_VEL: "ci-ephemeral-hmac-key-not-for-prod-0001"
      RAHAT_JWT_SECRET: "ci-ephemeral-jwt-secret-not-for-prod-0001"
      MDSW_BOUNDARY: "logistics_only"
      ALLOW_MOCK_ADAPTERS: "true"
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python ${{ env.PYTHON_VERSION }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: pip

      - name: Install dependencies + psycopg
        run: |
          python -m pip install --upgrade pip
          if [ -f "requirements.txt" ]; then
            pip install -r requirements.txt
          fi
          pip install "psycopg[binary]==3.2.*" pytest==8.* pytest-asyncio==0.24.* httpx==0.28.* alembic==1.14.*

      - name: Verify PostGIS extension
        run: |
          python -c "import psycopg; c=psycopg.connect('postgresql://rahat_ci:rahat_ci_password@localhost:5432/rahat_setu_test'); print(c.execute('SELECT PostGIS_Version();').fetchone()); c.close()"

      - name: Run DB migrations & integration tests
        run: |
          if [ -f "alembic.ini" ]; then
            alembic upgrade head
          fi
          if find tests/integration -name 'test_*.py' 2>/dev/null | grep -q .; then
            pytest tests/integration tests/security -v
          else
            echo "::notice::No integration tests found yet; PostGIS connectivity verified."
          fi

  sim-benchmark-smoke:
    name: Sim Benchmark Smoke (F-12)
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python ${{ env.PYTHON_VERSION }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: pip

      - name: Install simulation dependencies
        run: |
          python -m pip install --upgrade pip
          if [ -f "requirements.txt" ]; then
            pip install -r requirements.txt
          fi
          pip install numpy scipy matplotlib

      - name: Run deterministic Monte Carlo smoke check (seed=42, N=200)
        run: |
          if [ -f "services/sim/sim_benchmark.py" ]; then
            python services/sim/sim_benchmark.py --seed 42 --n-crashes 200 --out /tmp/sim_out
            ls -lh /tmp/sim_out
          else
            echo "::notice::services/sim/sim_benchmark.py not added yet; skipping sim smoke."
          fi

      - name: Upload sim smoke metrics
        if: hashFiles('/tmp/sim_out/*.json') != ''
        uses: actions/upload-artifact@v4
        with:
          name: sim-benchmark-smoke
          path: /tmp/sim_out/
          retention-days: 7

  web-and-pwa:
    name: Web Console & Field PWA Build
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Node.js ${{ env.NODE_VERSION }}
        uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}

      - name: Build, lint, test & enforce <50 KB PWA budget
        run: |
          build_app() {
            local APP_DIR="$1"
            local ENFORCE_BUDGET="$2"
            if [ ! -f "$APP_DIR/package.json" ]; then
              echo "::notice::$APP_DIR/package.json not present yet; skipping."
              return 0
            fi
            pushd "$APP_DIR" >/dev/null
            npm ci
            npm run lint --if-present
            npm run typecheck --if-present
            npm test --if-present -- --run
            npm run build
            if [ "$ENFORCE_BUDGET" = "true" ] && [ -d "dist" ]; then
              TOTAL_GZ=$(find dist -type f \( -name '*.js' -o -name '*.css' -o -name '*.html' \) -exec gzip -c {} + | wc -c)
              echo "Field PWA gzipped shell bytes: $TOTAL_GZ (max: $PWA_MAX_GZIP_BYTES)"
              if [ "$TOTAL_GZ" -gt "$PWA_MAX_GZIP_BYTES" ]; then
                echo "::error::Field PWA exceeds 50 KB gzipped budget ($TOTAL_GZ > $PWA_MAX_GZIP_BYTES)"
                exit 1
              fi
            fi
            popd >/dev/null
          }
          build_app "apps/web" "false"
          build_app "apps/field-pwa" "true"

      - name: Upload built frontend artifacts
        if: always() && (hashFiles('apps/web/dist/**') != '' || hashFiles('apps/field-pwa/dist/**') != '')
        uses: actions/upload-artifact@v4
        with:
          name: frontend-dist
          path: |
            apps/web/dist
            apps/field-pwa/dist
          retention-days: 7

  docker-build:
    name: Docker Build & Compose Validation
    runs-on: ubuntu-latest
    needs: [python-lint, python-test-sqlite, web-and-pwa]
    timeout-minutes: 15
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Validate Compose config (if present)
        run: |
          if [ -f "infra/docker/docker-compose.yml" ]; then
            docker compose -f infra/docker/docker-compose.yml config -q
          elif [ -f "docker-compose.yml" ]; then
            docker compose -f docker-compose.yml config -q
          else
            echo "::notice::No docker-compose.yml found yet; skipping compose validation."
          fi

      - name: Build API image (no push)
        run: |
          if [ -f "infra/docker/Dockerfile.api" ]; then
            docker buildx build \
              --file infra/docker/Dockerfile.api \
              --tag rahat-setu-api:${{ github.sha }} \
              --load .
          else
            echo "::notice::infra/docker/Dockerfile.api not present yet; skipping build."
          fi

  mdsw-copy-guard:
    name: Non-MDSW Intended-Use Guardrail (R-05)
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Check UI & API copy avoids prohibited diagnostic claims
        run: |
          PATTERN='(diagnoses TBI|predicts mortality|medical diagnosis|clinical triage engine|detects intracranial|prescribes treatment|replaces doctor|CDSCO-approved)'
          TARGET_DIRS=""
          for d in apps/web/src apps/field-pwa/src services/api/app; do
            [ -d "$d" ] && TARGET_DIRS="$TARGET_DIRS $d"
          done
          if [ -n "$TARGET_DIRS" ]; then
            if grep -rnE -i "$PATTERN" $TARGET_DIRS; then
              echo "::error::Prohibited diagnostic/MDSW wording detected! See docs/06-security-compliance/MEDICAL_DEVICE.md."
              exit 1
            fi
          fi
          echo "Non-MDSW wording guardrail passed."
```

### 4.2 `.github/workflows/security.yml`

```yaml
# RAHAT-SETU v2.1 — Security Scanning, Secrets & SBOM Pipeline
# Aligns with OWASP Top 10:2025 (A03 Software Supply Chain), CERT-In 2022,
# DPDP Rules 2025 (Rule 6 safeguards), and CDSCO/MD/GD/MDSW/01/2026 SBOM readiness.

name: Security

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]
  schedule:
    - cron: "0 21 * * 0"
  workflow_dispatch:

permissions:
  contents: read
  security-events: write

jobs:
  secret-scan:
    name: Gitleaks Secret Scan
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository with full history
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Run Gitleaks
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GITLEAKS_ENABLE_SUMMARY: true

  python-security:
    name: Bandit SAST & pip-audit
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Install Bandit & pip-audit
        run: |
          python -m pip install --upgrade pip
          pip install bandit==1.8.* pip-audit==2.7.*

      - name: Run Bandit SAST on Python services
        run: |
          TARGETS=""
          for d in services ai scripts; do
            if find "$d" -name '*.py' 2>/dev/null | grep -q .; then
              TARGETS="$TARGETS $d"
            fi
          done
          if [ -n "$TARGETS" ]; then
            bandit -r $TARGETS -ll -f json -o bandit-report.json || true
            bandit -r $TARGETS -ll
          else
            echo "::notice::No Python source files found yet; skipping Bandit."
          fi

      - name: Run pip-audit on requirements
        run: |
          if [ -f "requirements.txt" ]; then
            pip-audit -r requirements.txt --strict --format json --output pip-audit.json
          else
            echo "::notice::requirements.txt not present yet; skipping pip-audit."
          fi

      - name: Upload Python security reports
        if: always() && (hashFiles('bandit-report.json') != '' || hashFiles('pip-audit.json') != '')
        uses: actions/upload-artifact@v4
        with:
          name: python-security-reports
          path: |
            bandit-report.json
            pip-audit.json
          retention-days: 30

  npm-audit:
    name: npm Vulnerability Audit
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Node.js 22
        uses: actions/setup-node@v4
        with:
          node-version: "22"

      - name: Audit frontend lockfiles (high/critical gate)
        run: |
          for APP_DIR in apps/web apps/field-pwa; do
            if [ -f "$APP_DIR/package-lock.json" ]; then
              echo "Auditing $APP_DIR..."
              (cd "$APP_DIR" && npm audit --omit=dev --audit-level=high)
            else
              echo "::notice::$APP_DIR/package-lock.json not present yet; skipping."
            fi
          done

  codeql:
    name: CodeQL (${{ matrix.language }})
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy:
      fail-fast: false
      matrix:
        language: [python, javascript-typescript]
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Check if source files exist for ${{ matrix.language }}
        id: check-src
        run: |
          if [ "${{ matrix.language }}" = "python" ]; then
            COUNT=$(find services ai scripts tests -name '*.py' 2>/dev/null | wc -l)
          else
            COUNT=$(find apps packages -type f \( -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' \) 2>/dev/null | wc -l)
          fi
          echo "count=$COUNT" >> "$GITHUB_OUTPUT"
          echo "Detected $COUNT files for ${{ matrix.language }}"

      - name: Initialize CodeQL
        if: steps.check-src.outputs.count != '0'
        uses: github/codeql-action/init@v3
        with:
          languages: ${{ matrix.language }}
          queries: security-extended

      - name: Perform CodeQL Analysis
        if: steps.check-src.outputs.count != '0'
        uses: github/codeql-action/analyze@v3
        with:
          category: "/language:${{ matrix.language }}"

  trivy-and-sbom:
    name: Trivy Scan & CycloneDX SBOM
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Run Trivy filesystem vulnerability & misconfig scan
        uses: aquasecurity/trivy-action@0.29.0
        with:
          scan-type: fs
          scan-ref: .
          scanners: vuln,misconfig,secret
          severity: HIGH,CRITICAL
          exit-code: "1"
          ignore-unfixed: true
          format: sarif
          output: trivy-results.sarif

      - name: Upload Trivy SARIF to GitHub Security tab
        if: always() && hashFiles('trivy-results.sarif') != ''
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: trivy-results.sarif

      - name: Generate CycloneDX SBOM (JSON)
        uses: aquasecurity/trivy-action@0.29.0
        with:
          scan-type: fs
          scan-ref: .
          format: cyclonedx
          output: sbom-cyclonedx.json

      - name: Archive CycloneDX SBOM artifact (180-day traceability alignment)
        if: hashFiles('sbom-cyclonedx.json') != ''
        uses: actions/upload-artifact@v4
        with:
          name: rahat-setu-sbom-cyclonedx
          path: sbom-cyclonedx.json
          retention-days: 90

  pii-log-guard:
    name: Raw-PIN & MSISDN Log Hygiene Check
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Ensure logger statements never emit raw PIN or raw MSISDN
        run: |
          if find services -name '*.py' 2>/dev/null | grep -q .; then
            if grep -rnE 'logger\.(debug|info|warning|error|critical)\(.*(raw_pin|pin_6|raw_msisdn|msisdn["'\''\s]*[,)}])' services/; then
              echo "::error::Potential raw PIN or raw MSISDN logging detected! Use masked/HMAC fields only."
              exit 1
            fi
          fi
          echo "PII log hygiene check passed."
```

> **Action Pinning Hardening (v1 Production):** Before the 90-day pilot, pin every GitHub Action (`actions/checkout`, `trivy-action`, `gitleaks-action`, `codeql-action`) to an immutable full 40-char commit SHA via Dependabot/Renovate (`OWASP A03:2025 Software Supply Chain Failures`).

---

## 5. Environments & Promotion Flow

| Environment | Branch / Trigger | Database | External Adapters | Secrets Source | Approval Gate |
|---|---|---|---|---|---|
| **local / dev** | Feature branch | SQLite `3.46+` (`rahat_dev.db`) | Mocked Exotel/DLT/eDAR/TMS/Bhashini | `.env` (gitignored) | None |
| **ci** | PR / push | SQLite + `postgis/postgis:16-3.5` | Mocked (`ALLOW_MOCK_ADAPTERS=true`) | Ephemeral YAML test values | Automated gates |
| **staging** *(v1)* | Merge to `develop` | RDS PG 16 + PostGIS (`ap-south-1`, synthetic seed) | Exotel sandbox, ABDM sandbox, mock eDAR | AWS Secrets Manager (`staging/*`) | Auto-deploy after CI |
| **prod** *(v1)* | Annotated SemVer tag `v*.*.*` | RDS PG 16 Multi-AZ + PostGIS (`ap-south-1`) | Live DLT, Exotel, authorized eDAR/TMS | AWS Secrets Manager + KMS CMK (`prod/*`) | 2-person approval (`Lead` + `NHM/Dept POC`) |

---

## 6. Secrets Handling

- **Zero static cloud keys in GitHub:** Production `deploy.yml` authenticates via **GitHub OIDC → AWS IAM Role** scoped to a single ECR repo, ECS service, and S3 bucket in `ap-south-1`.
- **No secrets in repo or CI logs:** `K_srv` (Commit-Reveal pepper), `K_vel` (`msisdn_hmac` key), JWT RS256 private key, DLT webhook HMAC secret, and Exotel auth tokens live exclusively in **AWS Secrets Manager** (encrypted with KMS CMK, 90-day rotation plan).
- **Masked values only in CI:** Workflows only pass clearly dummy `ci-ephemeral-*` values so secret-scanning never triggers false alarms and real secrets can never leak into PR logs from forks.

---

## 7. Preview Deploys (v1)

- **Frontend PR Previews:** Optional ephemeral CloudFront/S3 prefix or Vercel/Cloudflare Pages preview **strictly pointed at synthetic `SIMULATED_SEED` hospital fixtures** (no live MSISDN/DLT hooks). Cleaned up on PR close.
- **API:** Pull requests run Docker buildx verification only; no public unauthenticated staging endpoints expose `POST /v2/sms/inbound` (`API-02`).

---

## 8. Rollback Strategy

| Layer | Rollback Trigger | Procedure | Target Time |
|---|---|---|---|
| **API / ECS Service** | `/v2/health` fails 3 probes, 5xx > `2%` for 5 min, or `API-03` p95 > `2s` | Revert ECS service to prior task definition SHA (`aws ecs update-service --force-new-deployment`) | **< 2 min** |
| **Frontend / PWA** | Broken ACK button, JS crash, or service-worker cache mismatch | Re-point CloudFront distribution to previous immutable S3 release prefix + `/*` invalidation + SW version bump | **< 3 min** |
| **Database (Alembic)** | Migration failure or data corruption | **Expand-and-contract** avoids destructive rollbacks; if severe, restore RDS snapshot PITR (`RPO ≤ 5 min`) | **< 30 min** |
| **Crypto / Secrets** | Suspected `K_srv` or `K_vel` compromise | Follow [RUNBOOK Playbook 8](RUNBOOK.md#playbook-8--suspected-raw-pin--pepper-k_srv-leak) | **< 15 min** |
