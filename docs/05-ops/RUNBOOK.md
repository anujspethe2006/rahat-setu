# RUNBOOK — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (On-Call Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [OBSERVABILITY](OBSERVABILITY.md) · [DEPLOYMENT](DEPLOYMENT.md) · [SLA](SLA.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md) · [THREAT_MODEL](../06-security-compliance/THREAT_MODEL.md)

---

## 1. On-Call Basics & Escalation Matrix

- **MVP (Hackathon):** 3-member Team Savyasachi shared roster — Rishabh (Backend/Crypto/Infra), Suraj (Routing/`DIGIPIN`/Sim), Anuj (UI/PWA/Demo).
- **v1 Pilot (1 District):** Primary on-call (`0.25 FTE` Ops SRE) backed by secondary escalation to Project Lead + District SHAS/`108` Control Room + Exotel NOC.
- **v1/v2 State Production (30 Districts):** 24×7 rotation aligned to `108` EMRI shift windows (06:00 / 14:00 / 22:00 IST), acknowledging **SEV-1 within 5 minutes**.

| Severity | Definition | Ack Target | Mitigate / Update Cadence | Escalate To |
|---|---|---|---|---|
| **SEV-1** | Core emergency trigger/routing down, RDS loss, audit-chain tamper, raw-PIN/PII leak, active security breach | **`≤ 5 min`** | Update every `15 min`; mitigate `≤ 30 min` | Lead + CISO + SHAS Dir. + CERT-In (6h) |
| **SEV-2** | DLT SMS outage (`>15%` fail), `>25%` stale hospitals, `reveal` brute-force wave, `eDAR` backlog spike | **`≤ 15 min`** | Update every `30 min`; mitigate `≤ 2 h` | Ops Lead + Carrier / District CDMO / SP |
| **SEV-3** | Bhashini ASR down (icon fallback OK), single-hospital `CT:DOWN` anomaly, NTP drift `>50 ms` | **`≤ 4 h`** | Next business day | Module Owner / NHM Monthly Audit |
| **SEV-4** | Cosmetic UI bug, doc typo, non-blocking CI flake | **`≤ 2 days`** | Sprint backlog | Repo PR queue |

---

## 2. Top 10 Failure Playbooks

### Playbook 1 — Stale Hospital CT / ICU Pulse (2 AM Outage) *(R-01)*
1. **Detect:** `StaleHospitalWave` alert (`>25%` CT hospitals age `>4h`).
2. **Impact:** Router lowers freshness weight automatically (`trust_score` decay) so stale facilities never win unverified over freshly ACKed ones.
3. **Act:**
   - Trigger automated 10s Exotel voice-confirm IVR blast to district `Arogya Mitra` desks (`Press 1 = CT UP, Press 2 = CT DOWN`).
   - Flag persistent non-responders in `108` Dispatch Console with yellow **`STALE — VERIFY BY CALL`** badge.
   - Notify District CDMO / SHAS Nodal if >3 private GJAY desks stay silent >8h.
4. **Verify:** Fresh pulse count returns `>90%` via `GET /v2/hospitals?district=SNG`.

### Playbook 2 — DLT SMS / Exotel IVR Outage or Wallet Drain *(R-08)*
1. **Detect:** `SmsWalletOrDltOutage` (`DLR fail >15%` or daily spend `>90%` cap).
2. **Act:**
   - Immediately check Exotel / DLT portal balance and carrier status page.
   - If **wallet drain / flood:** enable strict WAF rate-limit (`10 req/min/MSISDN_hash`) and disable non-life-critical `FF_FAMILY_SMS` temporarily; keep `CR`/`AK`/`SL` priority queue active.
   - If **primary carrier down:** switch outbound DLT adapter env to secondary aggregator (secondary TRAI PE-linked route) & notify `108` CAD to route purely via web console + voice call.
3. **Verify:** Send synthetic `RS2` test SMS to canary handset; confirm DLR `DELIVRD` `< 30s`.

### Playbook 3 — RDS PostgreSQL Failover / PostGIS Outage
1. **Detect:** `RdsPrimaryDown` (`/v2/health` reports `db: error`).
2. **Act (State Multi-AZ):** AWS RDS auto-promotes AZ-b standby in `60–120s`; verify API pool reconnects automatically via DNS.
3. **Act (Pilot Single-AZ):** Check AWS Health Dashboard (`ap-south-1`). If disk/AZ failure, launch PITR restore from latest snapshot (`RPO ≤ 5 min`, `RTO ≤ 30 min`, see Section 5).
4. **Degraded Continuity:** `108` dispatch falls back to last cached offline corridor JSON + static `DIGIPIN` lookup (`apps/field-pwa` offline mode) and phone confirmation to hospitals.
5. **Verify:** `SELECT PostGIS_Version();` + `GET /v2/health` + `GET /v2/audit/{sample}/timeline`.

### Playbook 4 — Commit-Reveal Brute Force / Locked Claims *(R-04)*
1. **Detect:** `RevealBruteForceSpike` (`>10` mismatches or `LOCKED` states in `5 min`).
2. **Act:**
   - Inspect `rahat_reveal_attempts_total` grouped by `actor_role` and `source_ip` (never log PIN!).
   - Temporarily revoke compromised EMT/PMAM JWT session (`users_roles.active = false`).
   - Do **not** unlock `reveal_state='LOCKED'` via DB edit! Require manual District Evaluation Committee (DEC) review with hospital MLC + police `eDAR` confirmation.
3. **Verify:** Anomaly drops to `0`; write incident note into `audit_events` (`MANUAL_SECURITY_REVIEW`).

### Playbook 5 — Private Hospital `CT:DOWN` Gaming / Gate Refusal *(R-03, R-07)*
1. **Detect:** `CtDownGamingAnomaly` or paramedic `API-07` logs `turned_away = true`.
2. **Immediate Patient Safety:** Ambulance app triggers instant reroute (`API-03` excluding offending `hospital_id`) so the victim reaches Backup #2 without delay.
3. **Accountability:** Ensure `E-06` (`paramedic_verifications`) captures timestamp, GPS proximity, `notes_code`, and `incident_id` — **never blaming the paramedic or bystander**.
4. **Escalate:** Auto-queue monthly report packet to **NHM / SHAS Odisha GJAY Audit Cell** and surface **CGRMS `14555`** grievance reference code to family/admin.

### Playbook 6 — Bhashini Odia ASR Outage or High WER *(R-06)*
1. **Detect:** `BhashiniAsrDegraded` (`p95 > 6s`, 5xx `>20%`, or `asr_icon_override_rate > 60%`).
2. **Act:** Flip `FF_BHASHINI_ASR = false` (no redeploy needed).
3. **User Impact:** Zero interruption — Field PWA & IVR default straight to **4-tap icons (`<6s`)** and DTMF keys `1/2/3`.
4. **Verify:** Re-enable only after Dhruva staging probe runs 10 clean Odia test utterances `< 3s` each.

### Playbook 7 — `eDAR` 24h/48h SLA Backlog Spike *(R-10)*
1. **Detect:** `EdarT6hBacklog` (`>5` RED cases with `<6h` remaining and `edar_status='PENDING'`).
2. **Act:**
   - Re-send `SL` SMS frame (`62 B`) to assigned PS SI + CC Station Inspector / SDPO desk.
   - Verify whether NIC `eDAR` SSO portal itself is down; if so, switch `FF_LIVE_EDAR_WRITE=false` and export downloadable signed JSON/PDF bundles (`API-09`) with timestamp proof so hospital `PM-RAHAT` Days 2–7 release is protected from admin delay.
3. **Verify:** Pending RED cases nearing breach drop below threshold; confirm breach log records systemic vs station-level cause.

### Playbook 8 — Suspected Raw-PIN / Pepper `K_srv` Leak *(R-11)*
1. **Detect:** `AuditChainBroken`, `Gitleaks` post-merge alert, or discovery of raw 6-digit PIN / `K_srv` in logs/tickets.
2. **Contain (`≤ 15 min`):**
   - Trigger **CERT-In 6-hour clock** immediately (Section 3).
   - Rotate `K_srv` (versioned key `K_srv_v2` in Secrets Manager): new commits use `v2`; legacy open `COMMITTED` incidents keep `v1` strictly inside KMS-protected enclave until revealed or expired (`30 days`).
   - Purge offending log stream/ticket copy per forensic hold rules (preserve sealed copy for CERT-In/legal investigation first!).
   - Run `GET /v2/audit/{id}/timeline` full-range verifier against S3 WORM root hashes to identify tampered rows.
3. **Escalate:** Mandatory Lead + Security Counsel + DPDP breach assessment (Section 4).

### Playbook 9 — Compromised Gateway mTLS Certificate / Rogue Webhook
1. **Detect:** Unexpected source IPs hitting `API-01`/`API-02`, HMAC failures, or carrier compromise advisory.
2. **Act:**
   - Immediately remove compromised cert thumbprint from ALB/NGINX trust store & rotate `DLT_HMAC_SECRET`.
   - Quarantine uncorroborated `incidents` created during the compromise window (`status='QUARANTINE_VERIFY'`), while **never dropping active real ambulance dispatches** without voice confirmation.
3. **Verify:** New mTLS handshake succeeds from carrier; rogue requests return `403`.

### Playbook 10 — Post-Deploy Regression / 5xx Spike
1. **Detect:** `ApiAvailabilityBurn` within `30 min` of a release.
2. **Act (`< 2 min`):**
   ```bash
   aws ecs update-service --cluster rahat-prod --service rahat-api \
     --task-definition rahat-api:<PREVIOUS_STABLE_REV> --force-new-deployment
   ```
   (For frontend regression: revert CloudFront origin path to previous S3 release prefix & invalidate `/*`.)
3. **Post-mortem:** Blameless 5-Whys doc within 48h; add regression test to `tests/unit` or `tests/integration` before re-promoting.

---

## 3. CERT-In 6-Hour Incident Reporting Procedure

Under **CERT-In Cyber Security Directions (28 Apr 2022)** (`IT Act s.70B(6)`), reportable incidents (unauthorized access, data breach, ransomware, DoS affecting critical service, integrity compromise) **must** be reported within **6 hours of noticing or being brought to notice**.

| Time from Detection | Action | Owner |
|---|---|---|
| **T+0:00** | Open SEV-1 war room; freeze/preserve CloudWatch + S3 WORM + DB snapshots; start stopwatch | On-Call SRE |
| **T+0:30** | Confirm reportability (is it one of CERT-In's 20 reportable incident types?) | Security Lead |
| **T+2:00** | Draft mandatory CERT-In report: incident type, exact UTC/IST timestamps (NIC/NPL-synced), affected IPs/systems, containment steps, estimated impact, POC details | Security Lead |
| **T+4:30** | Submit via official **CERT-In Incident Reporting Form** (`https://www.cert-in.org.in`) or `incident@cert-in.org.in` (encrypted PGP if sensitive); record Ticket ID | Lead + Govt Dept Nodal |
| **T+6:00** | **Hard statutory deadline** — retain acknowledgment PDF + hash in `audit_worm` bucket | Lead |
| **T+72h** | Follow-up Root Cause Analysis (RCA) & remediation evidence pack | Security Lead |

---

## 4. DPDP Act 2023 / Rules 2025 Breach Notification (Enforceable 13 May 2027)

Once **Phase 3 (Rule 7)** takes effect on **13 May 2027** (and voluntarily adopted during the pilot!):
1. **Without delay (initial notice):** Notify **affected Data Principals** (via SMS/Odia plain language if phone hash can be resolved securely via authorised DPDP contact channel — **never exposing bystander identity publicly!**) describing nature, timing, consequences, mitigation steps, and Grievance Officer contact.
2. **Data Protection Board of India (DPBI):** Submit initial breach intimation immediately upon confirmation, followed by detailed report (root cause, extent, remediation, affected count, notice copies) **within 72 hours** of becoming aware.
3. **Note for anonymous `MV Act s.134A` bystanders:** Because scene SMS logs strip raw MSISDN & store only `msisdn_hmac` and `commit_hash`, assess whether breach actually exposes identifiable bystander data before any unnecessary unmasking.

---

## 5. Backup / Restore & Disaster Recovery (`RPO / RTO`)

| Tier | `RPO` | `RTO` | Drill Cadence |
|---|---|---|---|
| **Pilot (Single-AZ RDS)** | **`≤ 5 min`** (WAL PITR) | **`≤ 30 min`** | Once pre-pilot + monthly snapshot restore test |
| **State HA (Multi-AZ RDS + `ap-south-2` DR)** | **`0–5 min`** (sync AZ-b; async Hyderabad) | **`≤ 2 min`** AZ fail / **`≤ 30 min`** region DR | Quarterly game-day failover drill |

```bash
# Point-in-Time Restore (AWS CLI — ap-south-1)
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier rahat-prod-pg \
  --target-db-instance-identifier rahat-prod-pg-restored \
  --restore-time "$(date -u -d '10 minutes ago' +%Y-%m-%dT%H:%M:%SZ)" \
  --db-subnet-group-name rahat-isolated-subnets \
  --vpc-security-group-ids "$DB_SG_ID"
```

---

## 6. Demo-Day Emergency Plan (Hackathon Judging & Video — 26 Dec 2026)

1. **Zero Wi-Fi Dependency (`Rule 03`):** Whole stack runs locally on `127.0.0.1` (SQLite + local seeded GeoJSON + pre-built PWA). Pre-test with **Airplane Mode ON** at H70.
2. **Pre-Recorded Backup:** Keep the exact `≤ 2:00` MP4 backup on both laptop desktop and USB drive in case live screen-share stalls.
3. **Instant Reset Script:** `python scripts/reset_demo.py` resets Sundargarh/Khordha seed (`OD-SNG-26-08841`, JP Hospital, CHC Lahunipara, RGH/Hi-Tech) in `< 2 seconds` between judge Q&A clicks.
4. **Offline Bhashini Switch:** Keep `FF_BHASHINI_ASR=false` during live pitch unless venue bandwidth is tested `< 150 ms`; demonstrate the `4-tap icon (<6s)` path reliably.
5. **Dual Power / Device Mirror:** Full battery + phone hotspot + second teammate laptop synced to the same Git tag (`v0.1.0-hackathon`) ready to swap in `< 15s`.
