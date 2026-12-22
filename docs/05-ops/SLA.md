# SLA — RAHAT-SETU v2.1 (B2G / NHM / SHAS / Police Service-Level Agreement)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead / Ops)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [OBSERVABILITY](OBSERVABILITY.md) · [RUNBOOK](RUNBOOK.md) · [INFRASTRUCTURE](INFRASTRUCTURE.md) · [COST](COST.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Scope & Applicability

This SLA defines measurable operational commitments between **RAHAT-SETU** (Operator), **Odisha Commerce & Transport Dept / NHM-SHAS (`108` EMRI)**, **empaneled GJAY/PM-RAHAT Hospitals (`Arogya Mitra` Desks)**, and **Odisha Police (`eDAR`)**.

- **MVP (Hackathon):** Best-effort local prototype demonstrating every timer (`90s`, `180s`, `24h`, `48h`, `T-6h`) accurately in simulation — **zero contractual penalty**.
- **v1 Pilot (90 Days, 1 District):** Non-punitive SLA reporting baseline establishing real-world Sundargarh/Khordha benchmarks.
- **v1/v2 Production (30 Districts / State MOU):** Binding KPIs attached to the GeM / state operations order.

---

## 2. Core Golden-Hour & Statutory SLA Commitments

| SLA Metric | Target | Measurement Basis | Breach Trigger / Action | Mapped ID |
|---|---|---|---|---|
| **Platform Availability (Critical Ingress & Routing)** | **`99.95%` / mo** *(≤ 21.9 min unplanned downtime)* | Synthetic probe every `30s` on `API-01`, `API-02`, `API-03`, `API-12` | Automated rollback + SEV-1 escalation | `API-01..03`, `API-12` |
| **Ops Portal / Analytics Availability** | **`99.9%` / mo** *(≤ 43.8 min/mo)* | CloudFront + web health check | SEV-2 ticket; dispatch unaffected via SMS/CAD | `F-06`, `F-09`, `F-11` |
| **`Arogya Mitra` (PMAM) ACK — Web** | **`≤ 90 s`** | `offered_at` → `acked_at` on desk browser (`E-03`) | Auto-escalates to **SMS `AK` fallback + simultaneous alert to Backup #2** | `F-06`, `API-04` |
| **`Arogya Mitra` (PMAM) ACK — SMS Fallback** | **`≤ 180 s`** | `sms_sent_at` → parsed `AK` frame received | Offer status → `EXPIRED`; promotes next CT-ready hospital immediately | `F-06`, `API-02`, `API-04` |
| **Hospital Shift Heartbeat TTL** | **`≤ 4 h`** (`14,400 s`) | `now − last_pulse_at` (`E-02`) | Freshness score decays; triggers 10s voice-confirm IVR | `F-06`, `API-05`, `R-01` |
| **Family Care-Location Odia SMS** | **`≤ 5 min`** from ACK | `acked_at` → carrier `DELIVRD` (`E-08`) | Retry ×3 w/ exponential backoff; fallback `108` call | `F-15` |
| **`eDAR` Police Auth Clock — `AMBER` (Non-Life-Threat)** | **`24 h`** stabilization window | `reveal_at` / intake → `authenticated_at` (`E-07`) | Automated `T-6h` **`SL` SMS nudge** (`62 B`) to PS SI | `F-09`, `API-08`, `PM-RAHAT` |
| **`eDAR` Police Auth Clock — `RED` (Life-Threat)** | **`48 h`** stabilization window | `reveal_at` / intake → `authenticated_at` (`E-07`) | Automated `T-6h` **`SL` SMS nudge** + `T-2h` SDPO CC | `F-09`, `API-08`, `PM-RAHAT` |
| **Recovery Point Objective (`RPO`)** | **`≤ 5 min`** | RDS WAL continuous archive (`ap-south-1`) | Verified by monthly restore drill | `RUNBOOK §5` |
| **Recovery Time Objective (`RTO`)** | **`≤ 30 min`** *(AZ failover `≤ 2 min`)* | Incident start → `/v2/health` healthy | Quarterly DR game-day audit | `RUNBOOK §5` |
| **CERT-In Cyber Incident Notice** | **`≤ 6 h`** | Detection → CERT-In submission receipt | Statutory obligation (`IT Act s.70B(6)`) | `RUNBOOK §3` |
| **DPDP Breach Notice (eff. 13 May 2027)** | **`≤ 72 h`** detailed DPBI report | Awareness → DPBI submission + user notice | Statutory (`Rule 7`, `DPDP Rules 2025`) | `RUNBOOK §4` |
| **Audit-Log Retention (India)** | **`≥ 180 days`** hot/WORM *(7 yr `eDAR`)* | S3 Object Lock `COMPLIANCE` (`ap-south-1`) | Zero premature deletion possible | `F-14`, `OBSERVABILITY §7` |

---

## 3. API Endpoint Latency Targets (`p95`, Steady State `ap-south-1`)

| Endpoint | Operation | `p50` | `p95` | `p99` | Hard Timeout |
|---|---|---:|---:|---:|---:|
| `API-01` `POST /v2/incidents/commit` | Register crash commitment | `60 ms` | `250 ms` | `500 ms` | `3 s` |
| `API-02` `POST /v2/sms/inbound` | Parse ASCII `<160 B`, strip PIN | `40 ms` | `150 ms` | `350 ms` | `2 s` |
| `API-03` `POST /v2/routing/etdc` | Rank capability-gated hospitals | `80 ms` | `300 ms` | `600 ms` | `3 s` |
| `API-04` `POST /v2/hospitals/{id}/ack` | PMAM accept/decline | `45 ms` | `180 ms` | `400 ms` | `3 s` |
| `API-05` `POST /v2/hospitals/{id}/pulse` | 1-tap shift heartbeat | `35 ms` | `120 ms` | `250 ms` | `2 s` |
| `API-06` `POST /v2/incidents/{id}/reveal` | Atomic single-use reveal | `70 ms` | `220 ms` | `450 ms` | `3 s` |
| `API-07` `POST /v2/incidents/{id}/verify-dropoff` | 2s paramedic check | `45 ms` | `180 ms` | `350 ms` | `3 s` |
| `API-08` `POST /v2/edar/{id}/authenticate` | Police SI SLA sign-off | `80 ms` | `300 ms` | `600 ms` | `5 s` |
| `API-09` `GET /v2/fhir/{id}/bundle` | NRCeS `FHIR R4` + `eDAR` JSON | `120 ms` | `450 ms` | `900 ms` | `5 s` |
| `API-10` `GET /v2/audit/{id}/timeline` | Verify & return hash chain | `90 ms` | `350 ms` | `750 ms` | `5 s` |
| `API-11` `GET /v2/hospitals` | Cached district list + freshness | `30 ms` | `100 ms` | `220 ms` | `2 s` |
| `API-12` `GET /v2/health` | Liveness + DB + `mdsw_boundary` | `10 ms` | `35 ms` | `80 ms` | `1 s` |

---

## 4. Shared Responsibility & Carve-Outs

1. **Telecom / Dead-Zone Exclusion (`R-02`):** Software SLA excludes RF dead zones (zero-bar ghat/forest corridors) and upstream BSNL/Jio/Airtel SMSC outages; native `sms:` retries queue locally on handset until 2G signal returns.
2. **Hospital Clinical & Gate Conduct (`R-07`):** Operator guarantees logging and rerouting **not** physical gate admission. Gate refusals or suspected `CT:DOWN` gaming escalate automatically to **SHAS Odisha GJAY Audit Cell** & **CGRMS `14555`**.
3. **Police Staffing (`R-10`):** Software guarantees timely `T-6h` nudge and 2-minute pre-filled `eDAR` packet; actual station verification remains under Odisha Police command.
4. **Scheduled Maintenance:** Zero-downtime blue/green deploys are default; any disruptive window requires `72h` advance notice and **must fall between `03:00–04:00 IST` Tue/Wed**, excluding festivals and severe weather alerts.

---

## 5. Escalation & Remedy Structure (State Production Contract)

| Breach Pattern | Remedy / Governance Action |
|---|---|
| Platform availability `< 99.95%` (monthly) | Credit `5%` of monthly managed-ops fee per `0.1%` below target (capped `25%`) + mandatory 48h RCA |
| Unresolved **SEV-1** `> 60 min` | Automatic escalation to Transport Commissioner / NHM Mission Director + standby manual `108` SOP |
| `> 3` confirmed gate refusals / `CT:DOWN` gaming flags at one GJAY hospital (`90 days`) | Show-cause dossier forwarded to **SHAS Odisha** for empanelment review under **10 Dec 2026 SOP** |
| Repeat `eDAR` SLA timeouts (`>15%` at a PS in 1 month) | Joint SP + Collector review of staffing/connectivity bottleneck |
| Security / CERT-In 6h miss | Contract cure notice (`15 days`) + mandatory third-party STQC re-audit at operator cost |

---

## 6. Support Hours & Contact Channels

- **SEV-1 / Active Crash Outage:** 24×7×365 pager + dedicated `108` bridge line (`≤ 5 min` ack).
- **Hospital / PS Onboarding & Queries:** `08:00–20:00 IST` Mon–Sat Odia/English helpdesk (email + toll-free ticket).
- **Status Page:** Public read-only status dashboard reporting district-level API uptime, carrier DLR health, and scheduled windows (*zero incident PII*).
