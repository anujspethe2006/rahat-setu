# INFRASTRUCTURE — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead / Cloud)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [DEPLOYMENT](DEPLOYMENT.md) · [OBSERVABILITY](OBSERVABILITY.md) · [COST](COST.md) · [SLA](SLA.md) · [SECURITY_ARCHITECTURE](../06-security-compliance/SECURITY_ARCHITECTURE.md)

---

## 1. Hosting & Data-Residency Strategy

- **MVP (Hackathon 95.5h):** Zero cloud dependency required — runs **100% offline** on a single laptop via `uvicorn` + SQLite `3.46+` + local Vite server (`Rule 03`). Optional `docker-compose.yml` mirrors PostGIS `16-3.5` for integration verification.
- **v1 Pilot & State Production:** **AWS Asia Pacific (Mumbai) — `ap-south-1`** *(commercial beachhead, verified pricing in [COST.md](COST.md))* with an **equivalent NIC MeghRaj / State Data Centre (OCAC Bhubaneswar) migration profile** once Odisha Commerce & Transport / NHM executes a formal MOU.
- **Why India-only (`ap-south-1` / MeghRaj):**
  1. **CERT-In Directions (28 Apr 2022):** 180-day rolling ICT logs **must** reside in India.
  2. **DPDP Act 2023 / DPDP Rules 2025:** Eliminates cross-border transfer exposure for emergency medical-logistics records and police `eDAR` packets.
  3. **State Procurement / GeM Localization:** Odisha govt contracts routinely mandate Indian sovereign/in-country storage.
  4. **Latency:** `< 35 ms` RTT from Bhubaneswar/Rourkela telecom gateways to Mumbai `ap-south-1` (`< 12 ms` to OCAC Bhubaneswar once migrated).

---

## 2. Network & Deployment Topology (AWS `ap-south-1`, 30-District HA Profile)

```mermaid
flowchart TB
  subgraph Citizens["Field & External Systems (India)"]
    BYST["2G Keypad Bystander<br/>Missed Call / SMS / IVR"]
    PWA["Rakshak / EMT<br/>Pre-Cached Field PWA (<50 KB)"]
    PMAM["Arogya Mitra Desk<br/>Browser / SMS Fallback"]
    SI["Police SI (eDAR)<br/>SSO Browser"]
    EXO["Exotel / DLT Gateway<br/>(IP Allowlist + mTLS / HMAC)"]
    BHAS["Bhashini Dhruva API<br/>(Optional M-02, HTTPS)"]
  end

  subgraph Edge["AWS Edge (ap-south-1)"]
    R53["Route 53 + ACM TLS 1.3"]
    WAF["AWS WAF<br/>Rate Limit + Geo/IP Rules"]
    CF["CloudFront + S3<br/>(Web Console & PWA Static)"]
    ALB["Application Load Balancer<br/>Public Subnets (2 AZs)"]
  end

  subgraph VPC["VPC 10.20.0.0/16 — ap-south-1 (2 Availability Zones)"]
    subgraph AppSub["Private App Subnets"]
      API1["API Task AZ-a<br/>FastAPI + Uvicorn (Fargate/EC2)"]
      API2["API Task AZ-b<br/>FastAPI + Uvicorn (Fargate/EC2)"]
      WRK["Worker Task<br/>90s/180s ACK Cascade & T-6h SLA"]
      OSRM["Self-Hosted OSRM<br/>Odisha Road Graph"]
    end
    subgraph DataSub["Isolated Data Subnets (No Internet Egress)"]
      RDSP[("RDS PostgreSQL 16 + PostGIS<br/>Primary (AZ-a) · gp3 Encrypted")]
      RDSS[("RDS Standby Replica (AZ-b)<br/>Multi-AZ Sync (State HA)")]
    end
  end

  subgraph SecOps["Security, Audit & Backup (ap-south-1)"]
    SM["AWS Secrets Manager<br/>K_srv · K_vel · JWT RS256 · DLT"]
    KMS["AWS KMS CMK<br/>Envelope Encryption (AES-256)"]
    CW["CloudWatch Logs (180d)<br/>NTP Synced (NIC/NPL-traceable)"]
    S3WORM["S3 Object Lock (COMPLIANCE)<br/>Audit Chain + DB Exports (180d–7y)"]
  end

  PWA --> R53 --> CF
  PMAM --> R53
  SI --> R53
  BYST --> EXO --> WAF --> ALB
  R53 --> WAF --> ALB
  ALB --> API1 & API2
  API1 & API2 --> OSRM
  API1 & API2 --> RDSP
  WRK --> RDSP
  RDSP -.sync.-> RDSS
  API1 & API2 -.opt.-> BHAS
  API1 & API2 --> SM & KMS
  API1 & API2 --> CW --> S3WORM
  RDSP --> S3WORM
```

### Key Network Security Controls
- **No public SSH:** Administration strictly via AWS Systems Manager (SSM) Session Manager with MFA & IAM logging.
- **Database isolation:** `rds` lives in isolated subnets; SG allows TCP `5432` **only** from the API/worker security group.
- **Gateway webhook protection:** `/v2/sms/inbound` (`API-02`) enforces Exotel/DLT IP allowlist + HMAC signature verification + WAF rate-limit rule (`≤ 100 req/min/source`, burst protected).
- **Clock sync (`CERT-In`):** All EC2/Fargate hosts use **Amazon Time Sync Service (`169.254.169.123`)**, and state/on-prem OCAC nodes sync directly to **`time.nplindia.org` / `samay1.nic.in`** (verifiable `< 50 ms` drift).

---

## 3. Compute Tiers: Pilot vs State Production vs National

| Component | MVP (Hackathon) | 1-District Pilot (`ap-south-1`) | 30-District State HA (`ap-south-1`) | National 1M inc/mo (Reference) |
|---|---|---|---|---|
| **API Runtime** | Local Uvicorn (`1` proc) | `EC2 t3.small` (`2 vCPU / 2 GB`, `$15.33/mo`) | 2× AZ `t3.small`/Fargate (`1 vCPU/2 GB` ea) + AutoScale | Multi-AZ EKS/ECS (`4–12` tasks) |
| **Database** | SQLite `3.46+` (WAL mode) | `RDS db.t3.small` PG 16 + PostGIS (`$35.77/mo`, single-AZ) | `RDS db.t3.small` Multi-AZ PG 16 + PostGIS (or `t4g.medium`) | `RDS r7g.xlarge` Multi-AZ + 2 Read Replicas |
| **Storage / Logs** | Local filesystem | `gp3` 20 GB + CloudWatch/S3 (`$15.00/mo` budget) | `gp3` 100 GB + S3 Object Lock WORM + CloudWatch 180d | `gp3` 1 TB + S3 WORM Glacier IR |
| **Routing (`F-05`)** | Seed matrix + Haversine | In-box Odisha OSRM graph (fallback Haversine) | Dedicated OSRM container (refreshed monthly) | Regional OSRM fleet + traffic feed |
| **Queue / Scheduler** | In-process `asyncio` loop | APScheduler + PG `FOR UPDATE SKIP LOCKED` | Dedicated worker task + SQS FIFO (`ap-south-1`) | SQS FIFO + ElastiCache Redis |
| **Static Web / PWA** | Vite dev/preview | S3 + CloudFront (OAC private bucket) | S3 + CloudFront + WAF | CloudFront multi-PoP India |
| **Monthly Cloud Baseline** | `₹0` | **`$66.10/mo`** (`₹86,840/yr` incl. 18% GST) | **`~3.5×` pilot** (`₹3,03,939/yr` incl. 18% GST)* | `$4,800/mo` (`₹5,25,506/mo` incl. GST) |

*\*See [COST.md](COST.md) for the exact reconciliation between bare blueprint infra (`₹3,03,939/yr`) and full WAF + S3 WORM + observability uplift (`₹29,160/mo`).*

---

## 4. Infrastructure-as-Code (`infra/terraform/`) Outline

`infra/terraform/` follows modular Terraform `1.9+` with remote state stored in S3 + DynamoDB locking (`ap-south-1`, SSE-KMS encrypted):

```text
infra/terraform/
├── bootstrap/                 # S3 state bucket + DynamoDB lock table
├── modules/
│   ├── vpc/                   # 2-AZ VPC, public/private/isolated subnets, VPC endpoints
│   ├── database/              # RDS PG 16 + PostGIS param group, KMS, PITR backups
│   ├── api_service/           # ECR, ECS/EC2, ALB, target group health check /v2/health
│   ├── static_frontend/       # S3 OAC + CloudFront for apps/web & apps/field-pwa
│   ├── audit_worm/            # S3 Object Lock COMPLIANCE (180d+), lifecycle rules
│   ├── secrets_kms/           # KMS CMK + Secrets Manager placeholders (K_srv, K_vel, JWT)
│   └── observability/         # CloudWatch log groups (180d), alarms, SNS ops topic
└── envs/
    ├── pilot/                 # 1-district Sundargarh budget ($66.10/mo target)
    └── odisha-state/          # 30-district Multi-AZ HA profile
```

### Container Layout (`infra/docker/`)
- `Dockerfile.api`: Multi-stage `python:3.12-slim` image, non-root user (`uid 10001`), read-only root filesystem compatible, `HEALTHCHECK` against `GET /v2/health`.
- `docker-compose.yml`: Brings up `api`, `web`, `field-pwa`, and `postgis/postgis:16-3.5` for local PG-parity testing (`mvp` profile can skip Postgres and run SQLite).

---

## 5. Scaling Strategy

- **Stateless API horizontal scaling:** Because `incidents`, `dispatch_offers`, and `audit_events` live in PostgreSQL/SQLite and idempotency keys are persisted atomically, API tasks scale horizontally (`1 → 10` tasks) on CPU `> 65%` or request latency p95 `> 400 ms`.
- **Single-writer lock for critical transitions:**
  - `POST /v2/incidents/{id}/reveal` (`API-06`) uses `UPDATE incidents SET reveal_state='REVEALED' ... WHERE incident_id=:id AND reveal_state='COMMITTED' AND reveal_tries<5` (atomic row lock, prevents race double-reveals).
  - `audit_events` (`E-04`) hash-chaining (`prev_hash`) serializes via PostgreSQL advisory lock per `incident_id` (`pg_advisory_xact_lock`) — avoids global write contention while keeping per-incident chains mathematically unbroken!
- **Peak surge handling:** Multi-vehicle highway crashes trigger bursty retries (10× normal SMS/min). SQS/DB-backed rate-limited worker absorbs DLT bursts so `API-01` and `API-03` stay `< 300 ms`.

---

## 6. Backups & Data Durability

| Asset | Backup Method | Frequency | Retention | Encryption | Cross-AZ / Copy |
|---|---|---|---|---|---|
| **RDS PostgreSQL 16** | Automated PITR + daily snapshots | Continuous WAL (5 min RPO) + daily 02:30 IST | 35 days automated + 1 yr monthly snapshot | KMS CMK (AES-256) | Multi-AZ standby (state HA); manual DR copy to `ap-south-2` (Hyderabad) — **still in India!** |
| **`audit_events` hash chain (`E-04`)** | Hourly JSONL export + root hash anchor | Hourly | **180 days min** (CERT-In); **7 yrs** for `eDAR`/medico-legal packets | KMS CMK + S3 Object Lock `COMPLIANCE` | S3 `ap-south-1` (11 9s durability) |
| **Seed & OSRM Graph** | Versioned S3 artifacts + Git LFS/manifest | Monthly / on OSM release | 12 months | SSE-S3 | Reproducible from `data/seed/` |
| **CycloneDX SBOMs** | CI artifact → S3 release prefix | Every release tag | 3 years | SSE-KMS | Tied to container image digest |

---

## 7. Cost-Saving Levers & Sponsor Credits

- **AWS Activate / Startup India Credits:** Eligible DPIIT-recognised startups receive `$1,000–$100,000` credits (covers Year 1–2 pilot & staging cloud bills down to `₹0` direct cash during validation).
- **NIC MeghRaj / State Data Centre:** Zero recurring VM mark-up post-MOU when handed over to Odisha Commerce & Transport / OCAC.
- **Self-hosted OSRM + Protomaps:** Eliminates per-query commercial Google Maps Distance Matrix bills (saves `₹4L–₹40L/yr` at statewide/national volume; see [COST.md](COST.md)).
- **ARM Graviton (`t4g.small`) & RDS Reserved Instances (1-yr):** ~20–38% compute savings over on-demand `t3.small` once pilot locks in.
- **Pre-cached `<50 KB` PWA (`F-03`):** Tiny edge footprint keeps CloudFront egress negligible even on 2G/3G networks.
