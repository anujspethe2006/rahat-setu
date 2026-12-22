# MAP.md — Navigation Index for RAHAT-SETU v2.1

> **Project:** RAHAT-SETU v2.1 (`Team Savyasachi`: Rishabh Shah [Lead], Suraj Saggam, Anuj Pethe) · **Total Docs:** `73` non-`.gitkeep` files (`69` Markdown + `openapi.yaml` + `2` GitHub Actions workflows + `.env.example`)  
> **Single Source of Truth:** [docs/00-overview/PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) · **Front Door:** [README.md](README.md)

---

## 1. Directory Tree (Every Actual File on Disk)

```text
rahat-setu/
├── README.md                          # Evaluator front door (all 8 CoERS sections + Rule 02)
├── MAP.md                             # This navigation map
├── CLAUDE.md                          # AI coding agent instructions & security invariants
├── AGENTS.md                          # Pointer to CLAUDE.md
├── CONTRIBUTING.md                    # Branching, Conventional Commits, PR checklist
├── SECURITY.md                        # Vulnerability disclosure & 6h CERT-In SLA
├── CHANGELOG.md                       # Keep a Changelog (v0.1.0 + Unreleased)
├── CODE_OF_CONDUCT.md                 # Short Contributor Covenant
├── .env.example                       # Every env var grouped by service (zero real secrets)
├── .github/workflows/
│   ├── ci.yml                         # 7 CI jobs (lint, SQLite/PostGIS, sim, <50KB PWA, MDSW copy guard)
│   └── security.yml                   # 6 security jobs (Gitleaks, Bandit, pip/npm-audit, CodeQL, Trivy/SBOM)
├── api/
│   └── openapi.yaml                   # Complete OpenAPI 3.1.0 contract (API-01..API-12, 87/87 refs valid)
└── docs/
    ├── 00-overview/
    │   ├── PROJECT_BRIEF.md           # Single source of truth (F-01..F-18, E-01..E-10, API-01..API-12)
    │   ├── VISION.md                  # 1/5/10-year horizon, north star, why now
    │   ├── PITCH.md                   # 30s Karp, 3-min pitch, 2:00 video shots, 28 tough Q&As
    │   └── HACKATHON_PLAN.md          # 3-person 92h/95.5h parallel schedule + cut list
    ├── 01-product/
    │   ├── PRD.md                     # Product requirements, NFRs, scope, release gates
    │   ├── PERSONAS.md                # P-01..P-06 grounded in NH-143 Sundargarh & Khordha
    │   ├── USER_JOURNEYS.md           # Current vs future Mermaid journeys + Rule 02 recoveries
    │   ├── USER_STORIES.md            # EP-01..EP-06, US-01..US-24 w/ Gherkin criteria
    │   ├── FEATURES.md                # F-01..F-18 matrix + runtime feature flags
    │   ├── ROADMAP.md                 # 95.5h MVP -> 90d pilot -> 30 Odisha dists -> 36 States
    │   ├── METRICS.md                 # North star, AARRR, analytics events, dashboards
    │   └── COMPETITIVE_ANALYSIS.md    # vs 108/EMRI, TAEI+iRAD/TARA, RED.Health, Medulance, GoodSAM
    ├── 02-design/
    │   ├── DESIGN_SYSTEM.md           # CoERS palette, Tailwind 4.3 @theme, Bahnschrift/Segoe/Nirmala
    │   ├── UI_SPEC.md                 # Wireframes: 4 Console Views + <50 KB Field PWA + 2G IVR
    │   ├── ACCESSIBILITY.md           # WCAG 2.2 AA, GIGW 3.0, exact contrast audit
    │   └── LOCALIZATION.md            # Odia/Hindi/EN, GSM-7 vs UCS-2, matra line-height
    ├── 03-engineering/
    │   ├── ARCHITECTURE.md            # C4 L1/L2/L3 + sequences + offline/sync + failure modes
    │   ├── TECH_STACK.md              # Verified Dec 2026 versions, licences, rejected alternatives
    │   ├── DATA_MODEL.md              # Mermaid ER + E-01..E-10 + PG 16-19/PostGIS 3.7 DDL
    │   ├── API_SPEC.md                # API-01..API-12 req/res JSON + GSM-7 byte & septet proof
    │   ├── INTEGRATIONS.md            # DIGIPIN, ELS 112, DLT, Exotel, Bhashini, ABDM, eDAR, TMS 2.0
    │   ├── FRONTEND.md                # React 19.3 console + vanilla TS <50KB PWA
    │   ├── BACKEND.md                 # FastAPI 0.168 modular monolith, atomic reveal, PIN scrubbing
    │   ├── CODING_STANDARDS.md        # Ruff, mypy, ESLint, non-MDSW vocabulary discipline
    │   ├── GIT_WORKFLOW.md            # Trunk-based MVP vs GitHub Flow v1
    │   ├── TESTING.md                 # Test pyramid, crypto tamper, Dak Bhawan & ETDC tests
    │   ├── PERFORMANCE.md             # SLOs, <50KB budget, 2G targets, k6 plan
    │   ├── ENVIRONMENT_SETUP.md       # Windows PowerShell + macOS/Linux 60s setup
    │   └── adr/                       # ADR-0000 template + ADR-0001..ADR-0006
    ├── 04-ai/
    │   ├── MODELS.md                  # M-01 deterministic ETDC, M-02 Bhashini Odia, M-03 MIST rules
    │   ├── PROMPTS.md                 # Zero LLM prompts in MVP; mist-v1.0.0 schema + guardrails
    │   ├── AI_EVALS.md                # N=1,000 Monte Carlo 3x3 sweep + Odia WER bench (Rule 02)
    │   ├── DATA_PIPELINE.md           # OSM Overpass + SHAS/PM-JAY + SIMULATED_SEED lineage
    │   └── RESPONSIBLE_AI.md          # MeitY 7 Sutras, HITL L0-L1, rural/tribal fairness
    ├── 05-ops/
    │   ├── CICD.md                    # Inline YAML + stages + rollback
    │   ├── INFRASTRUCTURE.md          # AWS ap-south-1 vs NIC MeghRaj + Terraform outline
    │   ├── DEPLOYMENT.md              # Offline MVP + blue/green prod deploy
    │   ├── OBSERVABILITY.md           # Structured redacted logs, OTel, CERT-In 180d
    │   ├── RUNBOOK.md                 # SEV-1..4, 10 playbooks, CERT-In 6h, demo backup
    │   ├── COST.md                    # ₹3.56L pilot, ₹50.45L state, 100/10k/1M scale
    │   └── SLA.md                     # 90s/180s ACK, 24h/48h eDAR, RPO<=5m/RTO<=30m
    ├── 06-security-compliance/
    │   ├── SECURITY_ARCHITECTURE.md   # OWASP 2025 + LLM 2025, mTLS/JWT/KMS, VAPT
    │   ├── THREAT_MODEL.md            # STRIDE + 7-row v1 vs v2.1 attack matrix
    │   ├── PRIVACY.md                 # DPDP Act s.7(f), Rules 2025 Ph1/2/3, zero scene PII
    │   ├── COMPLIANCE.md              # Full India + Global statutory matrix
    │   ├── RISK_REGISTER.md           # R-01..R-12 (Munger pre-mortem)
    │   └── MEDICAL_DEVICE.md          # CDSCO/MD/GD/MDSW/01/2026 (21 Jul 2026) non-MDSW proof
    ├── 07-business/
    │   ├── BUSINESS_MODEL.md          # Lean canvas, B2G SLA, moat
    │   ├── GTM.md                     # 90-day Sundargarh + Khordha pilot + 7-actor incentives
    │   ├── FINANCIALS.md              # 3-yr P&L, 0.55 lives/yr BE, grant pathways
    │   ├── IMPACT.md                  # Theory of change, SDGs, DiD eval plan
    │   └── PROCUREMENT.md             # N.B.S. Rajput/NHM/Police, GFR 2017, GeM, localization
    └── 08-project/
        ├── BACKLOG.md                 # Epics 0-6, ready-to-paste GitHub Issues (RS-001..RS-606)
        ├── TEAM.md                    # Team Savyasachi RACI & sync cadence
        └── GLOSSARY.md                # All India/Odisha/road-safety acronyms
```

---

## 2. "Where Do I Find…?" Table

| Question | Go To |
|---|---|
| What are the canonical feature/entity/API/risk IDs? | [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) |
| How does RAHAT-SETU beat `108`, `TAEI`, `RED.Health`, `GoodSAM`? | [COMPETITIVE_ANALYSIS.md](docs/01-product/COMPETITIVE_ANALYSIS.md) |
| Exact `80/38/32/65/62 B` ASCII & `89/38/36/74/69` GSM-7 septets? | [API_SPEC.md](docs/03-engineering/API_SPEC.md) · [openapi.yaml](api/openapi.yaml) |
| Why Commit-Reveal beats bearer HMAC? | [THREAT_MODEL.md](docs/06-security-compliance/THREAT_MODEL.md) · [ADR-0002](docs/03-engineering/adr/ADR-0002-hash-commit-reveal-rahveer.md) |
| Why we stay outside `CDSCO` MDSW 2026? | [MEDICAL_DEVICE.md](docs/06-security-compliance/MEDICAL_DEVICE.md) · [ADR-0003](docs/03-engineering/adr/ADR-0003-non-mdsw-deterministic-etdc.md) |
| Exact bottom-up ₹ cost & break-even? | [COST.md](docs/05-ops/COST.md) · [FINANCIALS.md](docs/07-business/FINANCIALS.md) |
| 28 tough judge Q&As + `2:00` video shot list? | [PITCH.md](docs/00-overview/PITCH.md) |
| 92h/95.5h hour-by-hour build plan & GitHub Issues? | [HACKATHON_PLAN.md](docs/00-overview/HACKATHON_PLAN.md) · [BACKLOG.md](docs/08-project/BACKLOG.md) |
| Exact WCAG AA contrast-safe CoERS colors? | [DESIGN_SYSTEM.md](docs/02-design/DESIGN_SYSTEM.md) · [ACCESSIBILITY.md](docs/02-design/ACCESSIBILITY.md) |
| How to run tests & simulate `N=1,000` crashes? | [TESTING.md](docs/03-engineering/TESTING.md) · [AI_EVALS.md](docs/04-ai/AI_EVALS.md) |

---

## 3. Document Dependency Graph

```mermaid
flowchart TD
    PB["PROJECT_BRIEF.md\n(Single Source of Truth)"] --> PRD["01-product/*"]
    PB --> DES["02-design/*"]
    PB --> ENG["03-engineering/* + openapi.yaml"]
    PB --> AI["04-ai/*"]
    PB --> OPS["05-ops/* + workflows/*"]
    PB --> SEC["06-security-compliance/*"]
    PB --> BIZ["07-business/*"]
    PB --> PRJ["08-project/*"]
    PRD --> ENG
    ENG --> OPS
    ENG --> SEC
    SEC --> PITCH["00-overview/PITCH.md"]
    BIZ --> PITCH
    OPS --> PITCH
    PITCH --> README["README.md"]
```

---

## 4. Recommended Reading Orders
- **Hackathon Judge (5 min):** [README.md](README.md) → [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) → [COMPETITIVE_ANALYSIS.md](docs/01-product/COMPETITIVE_ANALYSIS.md) → [THREAT_MODEL.md](docs/06-security-compliance/THREAT_MODEL.md) → [COST.md](docs/05-ops/COST.md)
- **New Developer (15 min):** [CLAUDE.md](CLAUDE.md) → [ENVIRONMENT_SETUP.md](docs/03-engineering/ENVIRONMENT_SETUP.md) → [ARCHITECTURE.md](docs/03-engineering/ARCHITECTURE.md) → [API_SPEC.md](docs/03-engineering/API_SPEC.md) → [BACKLOG.md](docs/08-project/BACKLOG.md)
- **Designer (10 min):** [PERSONAS.md](docs/01-product/PERSONAS.md) → [DESIGN_SYSTEM.md](docs/02-design/DESIGN_SYSTEM.md) → [UI_SPEC.md](docs/02-design/UI_SPEC.md) → [ACCESSIBILITY.md](docs/02-design/ACCESSIBILITY.md) → [LOCALIZATION.md](docs/02-design/LOCALIZATION.md)
- **AI Coding Agent:** [CLAUDE.md](CLAUDE.md) → [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) → [DATA_MODEL.md](docs/03-engineering/DATA_MODEL.md) → [openapi.yaml](api/openapi.yaml) → [TESTING.md](docs/03-engineering/TESTING.md)
