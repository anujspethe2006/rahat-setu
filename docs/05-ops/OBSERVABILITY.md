# OBSERVABILITY — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead / SRE)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [INFRASTRUCTURE](INFRASTRUCTURE.md) · [RUNBOOK](RUNBOOK.md) · [SLA](SLA.md) · [PRIVACY](../06-security-compliance/PRIVACY.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Three Pillars + Statutory Log Mandate

- **MVP (Hackathon):** Structured JSON logs to `stdout` with PII scrubber middleware, hash-chained `audit_events` verifier (`F-14`, `API-10`), and `/v2/health` (`API-12`) readiness JSON.
- **v1 (Pilot & State Production):** Full **OpenTelemetry (`OTel`)** collector → **AWS CloudWatch Logs / Grafana Cloud India (`ap-south-1`)** + Prometheus metrics + X-Ray/Tempo traces + **S3 Object Lock (`COMPLIANCE`) 180-day immutable archive** satisfying **CERT-In Directions (28 Apr 2022)**.

---

## 2. Structured Logging (Zero Scene PII, Zero Raw PIN)

Every log line is single-line UTF-8 JSON emitted via `structlog` / Python `logging` with a mandatory redaction processor (`R-11`, enforced in CI by `pii-log-guard` in [`security.yml`](../../.github/workflows/security.yml)).

### Example Log Record
```json
{
  "ts": "2026-12-22T17:40:00.142Z",
  "ist": "2026-12-22T23:10:00.142+05:30",
  "level": "INFO",
  "service": "rahat-api",
  "env": "prod",
  "trace_id": "7f3a1c90e4b2a1019c8e12a34f567890",
  "route": "POST /v2/incidents/commit",
  "api_id": "API-01",
  "incident_id": "OD-SNG-26-08841",
  "actor_role": "GW_EXOTEL",
  "district_code": "SNG",
  "ingress_mode": "IVR_2G",
  "commit_prefix": "396cfedb",
  "status_code": 201,
  "latency_ms": 84.2,
  "mdsw_boundary": "logistics_only"
}
```

### Mandatory Redaction Denylist
| Field / Pattern | Action in Logs | Rationale |
|---|---|---|
| `pin`, `pin_6`, `raw_pin`, `\b\d{6}\b` near `pin`/`RV` | **DROP** → `[REDACTED_PIN]` | Commit-Reveal security (`F-04`, `R-11`) |
| `msisdn`, `+91\d{10}`, `\b[6-9]\d{9}\b` | **HASH** → `msisdn_hmac[0:12]` | `MV Act s.134A` anonymity & `DPDP` minimization |
| `aadhaar`, `\b\d{4}\s?\d{4}\s?\d{4}\b` | **DROP** → `[REDACTED_UID]` | Zero Aadhaar at scene (`Aadhaar Act 2016`) |
| `Authorization`, `X-DLT-Signature`, `K_srv`, `K_vel` | **DROP** → `[REDACTED_SECRET]` | Credential protection (`OWASP A09:2025`) |
| `transcript_raw` (optional `M-02` Bhashini) | **EPHEMERAL / DROP** after `M-03` tags extracted | Prevents accidental bystander name/voice-PII storage |
| Exact `lat,lon` in *unauthenticated* access logs | Coarsen to `DIGIPIN` 6-char prefix (`2M2-KC6`) | Victim privacy (`DPDP Rules 2025`) |

---

## 3. Core Metrics Taxonomy (Prometheus / CloudWatch)

| Metric Name | Type | Labels | Mapped ID | Target / Meaning |
|---|---|---|---|---|
| `rahat_http_request_duration_ms` | Histogram | `api_id`, `method`, `status` | `API-01..API-12` | `p95 ≤ 300 ms` (`API-03`), `≤ 500 ms` (`API-01`) |
| `rahat_incidents_committed_total` | Counter | `district`, `ingress_mode`, `severity_tier` | `F-01`, `F-03`, `E-01` | Incident volume by 2G SMS / IVR / PWA |
| `rahat_routing_trap_avoided_total` | Counter | `district`, `skip_reason` | `F-05` | `NO_CT_24X7` / `NO_TRAUMA_TEAM` / `STALE_PULSE` skips |
| `rahat_pmam_ack_latency_seconds` | Histogram | `district`, `channel` (`web`/`sms`) | `F-06`, `API-04` | Web SLA `≤ 90s`, SMS fallback `≤ 180s` |
| `rahat_hospital_pulse_age_seconds` | Gauge | `hospital_id`, `district` | `F-06`, `API-05` | Freshness decay starts at `14,400s` (4h TTL) |
| `rahat_reveal_attempts_total` | Counter | `result` (`ok`/`mismatch`/`locked`/`replay`) | `F-04`, `API-06` | Detects PIN brute-force or hijack probes |
| `rahat_dropoff_turnaway_total` | Counter | `hospital_id`, `district`, `notes_code` | `F-10`, `API-07` | Tracks `CT:DOWN` gaming & gate refusals (`R-03`, `R-07`) |
| `rahat_edar_sla_breach_total` | Counter | `district`, `ps_code`, `severity_tier` | `F-09`, `API-08` | Missed `24h` AMBER / `48h` RED police auth clock |
| `rahat_sms_outbound_total` | Counter | `frame_type`, `status` (`sent`/`dlr_fail`) | `F-01`, `F-15`, `E-08` | DLT spend & wallet burn-rate guard (`R-08`) |
| `rahat_sms_daily_spend_inr` | Gauge | `district` | `R-08`, `COST` | Alerts at `75%` / `90%` daily budget cap |
| `rahat_audit_chain_verify_ok` | Gauge | `district` | `F-14`, `API-10` | `1` = intact SHA-256 chain; `0` = **SEV-1 tamper alert** |
| `rahat_ntp_clock_drift_ms` | Gauge | `host` | `CERT-In 2022` | Must stay `< 50 ms` against NIC/NPL reference |

---

## 4. Distributed Tracing (OpenTelemetry)

- **SDK:** `opentelemetry-sdk` + `opentelemetry-instrumentation-fastapi` + `opentelemetry-instrumentation-sqlalchemy` + `httpx`.
- **Sampling:** `100%` of error traces, `100%` of `API-06` (`reveal`) and `API-07` (`verify-dropoff`) security-sensitive calls, `20%` head-sampled on read-only `API-11`/`API-12`.
- **Golden-Hour Span Tree:** `sms_inbound` → `digipin_encode` → `commit_hash_insert` → `etdc_rank` → `offer_dispatch` → `pmam_ack` → `edar_draft_export`.
- **Trace Export:** OTLP/gRPC to local collector inside VPC (`ap-south-1`), **zero third-party US/EU SaaS egress** (`DPDP` residency).

---

## 5. Dashboards & Alert Rules

### Four Operational Dashboards
1. **Golden Hour Live Ops (`SHAS / 108`):** Active `RED`/`AMBER` incidents, median `ETDC`, ACK latency p50/p95 (`90s`/`180s` bars), hospitals with stale pulses (`>4h`).
2. **PM-RAHAT & eDAR Clock (`Police SP / Transport Dept`):** Cases approaching `T-6h` expiry, overdue `24h/48h` buckets by PS, median SI auth time (target ~2 min).
3. **Integrity & Anti-Gaming (`NHM GJAY Audit`):** `DECLINE` / `CT:DOWN` rate by hospital (`R-03`), turn-away log (`R-07`), `reveal` mismatch/locked anomalies (`R-04`), audit-chain status (`F-14`).
4. **Infra, DLT Burn & SRE (`Team Savyasachi / Ops`):** Error rates, RDS connections/CPU, SMS DLR %, daily ₹ burn vs cap, NTP clock drift, optional Bhashini latency/cost.

### Alert Thresholds & Routing

| Alert Name | Condition | Severity | Channel | Playbook |
|---|---|---|---|---|
| `AuditChainBroken` | `rahat_audit_chain_verify_ok == 0` | **SEV-1** | Pager + SMS + Lead call | [Playbook 8](RUNBOOK.md#playbook-8--suspected-raw-pin--pepper-k_srv-leak) |
| `ApiAvailabilityBurn` | 5xx > `2%` for `3 min` or `/v2/health` fail `2×` | **SEV-1** | Pager + SMS | [Playbook 10](RUNBOOK.md#playbook-10--post-deploy-regression--5xx-spike) |
| `RdsPrimaryDown` | DB probe fails `> 30s` | **SEV-1** | Pager + SMS | [Playbook 3](RUNBOOK.md#playbook-3--rds-postgresql-failover--postgis-outage) |
| `RevealBruteForceSpike` | `mismatch` or `locked` > `10 / 5 min` | **SEV-2** | Slack/Ops + Security lead | [Playbook 4](RUNBOOK.md#playbook-4--commit-reveal-brute-force--locked-claims) |
| `SmsWalletOrDltOutage` | DLR fail > `15%` for `10 min` or spend > `90%` cap | **SEV-2** | Pager + Ops | [Playbook 2](RUNBOOK.md#playbook-2--dlt-sms--exotel-ivr-outage-or-wallet-drain) |
| `StaleHospitalWave` | `> 25%` CT-capable hospitals pulse age `> 4h` | **SEV-2** | Ops + District CDMO | [Playbook 1](RUNBOOK.md#playbook-1--stale-hospital-ct--icu-pulse-2-am-outage) |
| `EdarT6hBacklog` | `> 5` RED cases with `< 6h` left & un-ACKed SI | **SEV-2** | Ops + SP/eDAR Nodal | [Playbook 7](RUNBOOK.md#playbook-7--edar-24h48h-sla-backlog-spike) |
| `CtDownGamingAnomaly` | Single GJAY hospital `CT:DOWN` / decline > `3×` peer avg | **SEV-3** | Monthly NHM Audit Queue | [Playbook 5](RUNBOOK.md#playbook-5--private-hospital-ctdown-gaming--gate-refusal) |
| `BhashiniAsrDegraded` | `M-02` p95 `> 6s` or HTTP 5xx `> 20%` | **SEV-3** | Slack (auto-fallback active) | [Playbook 6](RUNBOOK.md#playbook-6--bhashini-odia-asr-outage-or-high-wer) |
| `NtpClockDriftHigh` | `abs(drift_ms) > 50` for `5 min` | **SEV-3** | Ops ticket (CERT-In) | Re-sync Chrony to NIC/NPL |

---

## 6. Optional AI / ASR Observability (`M-02` Bhashini & `M-03` Normalizer)

*(Active only when `FF_BHASHINI_ASR=true`.)*
- **Note:** `M-01` (deterministic `ETDC` scorer) is **non-LLM/non-ML** (`₹0` token cost); `M-03` is a deterministic regex/keyword normalizer (`₹0` token cost).
- **Per-call metrics for `M-02` (`IndicConformer` Odia `or`):** `asr_latency_ms` (target `< 3,500 ms` p95), `asr_http_status`, `asr_audio_duration_sec`, `asr_confidence_bucket`, `asr_icon_override_rate` (fraction of users discarding ASR result for 4-tap icons — proxy for field WER spikes!), and `asr_estimated_cost_inr` (currently `₹0` on govt Dhruva tier;contingency `₹0.04–₹0.05/call` tracked in [COST.md](COST.md)).
- **No raw audio retention:** Audio buffers are discarded in memory immediately after transcription unless an explicit opt-in consent benchmark run is flagged in staging.

---

## 7. CERT-In 180-Day Log Retention & NTP Compliance

- **Statutory Anchor:** *CERT-In Cyber Security Directions (28 Apr 2022)* under **IT Act s.70B(6)**.
- **Retention:** CloudWatch Logs keep **30 days hot** + auto-subscription to Kinesis Firehose → **S3 Object Lock (`COMPLIANCE` mode, `ap-south-1`)** with **180-day immutable retention** (extended to **7 years** for `E-04`/`E-07` medico-legal audit snapshots).
- **Log Scope Included:** ALB access logs, WAF logs, API structured JSON logs, DB audit logs (`pgaudit`), SSM/IAM CloudTrail logs, VPC Flow Logs, SMS gateway webhook audit metadata.
- **Time Synchronization:** All nodes run Chrony synchronized to **Amazon Time Sync Service (`169.254.169.123`)** (AWS) or **`samay1.nic.in` / `time.nplindia.org`** (MeghRaj/on-prem); drift exported continuously via `rahat_ntp_clock_drift_ms` so every log timestamp is forensically defensible.
