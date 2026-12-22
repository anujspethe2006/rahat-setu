# API_SPEC — RAHAT-SETU v2.1
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah & Suraj Saggam** · Status: **Baseline v1.0** · Last updated: **2026-12-23**
> Related: [OpenAPI 3.1 (`api/openapi.yaml`)](../../api/openapi.yaml) · [DATA_MODEL](DATA_MODEL.md) · [ARCHITECTURE](ARCHITECTURE.md) · [INTEGRATIONS](INTEGRATIONS.md)

---

## 1. Conventions

- **Protocol & Versioning:** REST over HTTPS (TLS 1.3 in v1), URL path prefix `/v2`. Wire SMS frame prefix remains `RS2`.
- **Content-Type:** `application/json` (UTF-8), except webhook compatibility notes for raw GSM-7 SMS bodies wrapped in JSON by the aggregator.
- **Idempotency:** All mutating endpoints (`POST` on `API-01`, `API-02`, `API-04`, `API-06`, `API-07`, `API-08`) require or support the `Idempotency-Key` header (`1–64` ASCII chars, 24h TTL). Duplicate keys return the cached status code & body with `X-Idempotency-Replayed: true`.
- **Authentication & Scopes:**
  - `mTLS` (`GW`): Telecom/DLT gateway client cert (`API-01`, `API-02`).
  - `Bearer JWT` (`RS256` in v1 / `HS256` local demo secret in MVP): Roles `CAD_108`, `PMAM`, `ER_VIEW`, `POLICE_SI`, `NHM_AUDIT`, `ADMIN`.
  - `HMAC-SHA256` (`X-Signature`): Inbound DLT SMS webhooks (`API-02`) and SMS ACK bridge (`API-04`).
  - `Public`: `API-12` (`/v2/health`) only.
- **Pagination:** `limit` (`1..100`, default `25`) + `cursor` (opaque base64 token) on list endpoints (`API-11`).
- **Standard Error Envelope:**
```json
{
  "error": {
    "code": "ERR_REVEAL_MISMATCH",
    "message": "Commit hash did not match supplied PIN/preimage.",
    "request_id": "req_01JFZ9K8W2Q3",
    "details": { "reveal_tries": 2, "max_tries": 5 }
  }
}
```
- **Common Error Codes:** `400 ERR_INVALID_FRAME`, `401 ERR_UNAUTHORIZED`, `403 ERR_FORBIDDEN_ROLE`, `403 ERR_REVEAL_MISMATCH`, `404 ERR_NOT_FOUND`, `409 ERR_DUPLICATE_COMMIT`, `409 ERR_ALREADY_REVEALED`, `422 ERR_VALIDATION_FAILED`, `423 ERR_REVEAL_LOCKED`, `429 ERR_RATE_LIMITED`, `503 ERR_DEP_UNAVAILABLE`.
- **GSM-7 SMS Wire Format Reference** *(note: `|` pipe is an extended GSM 03.38 char = **2 septets**, still far below the 160-septet single-SMS ceiling!)*:

| Frame | Direction | Exact ASCII Payload | ASCII Bytes | GSM-7 Septets |
|---|---|---|---:|---:|
| `CR` | GW/App → Core | `RS2\|CR\|396cfedb44971d30c330a335\|21.8832,84.9381\|2M2KC6K2TM\|M2\|H0\|B1\|U1\|T6b2ab5f0` | **80 B** | 89 |
| `2G-TXT` | Keypad → GW | `RS2 21.8832 84.9381 M2 H0 B1 U1 849217` | **38 B** | 38 |
| `RV-SMS` | EMT fallback | `RS2\|RV\|OD-SNG-26-08841\|849217\|OK` | **32 B** | 36 |
| `AK` | PMAM → Core | `RS2\|AK\|OD-SNG-26-08841\|JPRKL01\|CT:Y\|IC:4\|OT:Y\|GJ:Y\|PK:Y\|T6b2ab64a` | **65 B** | 74 |
| `SL` | Core → PS SI | `RS2\|SL\|OD-SNG-26-08841\|PS:LAHN\|LV:RED\|REM:06H\|EDAR:PEND\|AUTH:1` | **62 B** | 69 |

- **Public SHA-256 Test Vector (NO `K_srv` — doc/unit-test reproducibility only):**
  - Preimage: `9876543210|21.8832,84.9381|1797961200|849217` (`ts = 0x6b2ab5f0` = `2026-12-22T23:10:00+05:30`)
  - `SHA-256`: `396cfedb44971d30c330a3350e23ca85d34cf09450f4d56353d7bd3efaeea92c`
  - `p24` (`H[0:24]`): `396cfedb44971d30c330a335`
  - **Production `Mode A` prepends server pepper `K_srv` inside `SHA-256(K_srv || MSISDN || geo || ts || PIN_6)`** so 6-digit PINs cannot be brute-forced offline!

---

## 2. Endpoint Reference (`API-01` – `API-12`)

### `API-01` — `POST /v2/incidents/commit`
Register a crash commitment (zero raw PIN / zero raw MSISDN).  
**Auth:** `mTLS (GW)` or `Bearer JWT (CAD_108 / RAKSHAK_PWA)` · **Rate Limit:** `30 req/min` per GW/device (`60/min` burst) · **Idempotent:** Required (`Idempotency-Key`).

Request (`201 Created` or `200 OK` if deduped within `±500m, ±15m`):
```json
{
  "commit_hash": "396cfedb44971d30c330a3350e23ca85d34cf09450f4d56353d7bd3efaeea92c",
  "commit_prefix": "396cfedb44971d30c330a335",
  "msisdn_hmac": "a8f3d901c2b7e5f61234567890abcdef1234567890abcdef1234567890abcdef",
  "ingress_mode": "IVR_2G",
  "lat": 21.8832,
  "lon": 84.9381,
  "digipin": "2M2-KC6-K2TM",
  "triage_flags": { "M": "M2", "H": "H0", "B": "B1", "U": "U1" },
  "event_ts": 1797961200,
  "cr_frame_raw": "RS2|CR|396cfedb44971d30c330a335|21.8832,84.9381|2M2KC6K2TM|M2|H0|B1|U1|T6b2ab5f0"
}
```
Response (`201 Created`):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "temp_victim_uuid": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "digipin": "2M2-KC6-K2TM",
  "severity_tier": "RED",
  "reveal_state": "COMMITTED",
  "deduped": false,
  "auth_window_hr": 48,
  "created_at": "2026-12-22T17:40:02Z"
}
```
Errors: `400`, `401`, `409 ERR_DUPLICATE_COMMIT`, `422`, `429`.

---

### `API-02` — `POST /v2/sms/inbound`
Parse incoming GSM-7 ASCII `<160B` (`2G-TXT`, `RV-SMS`, `AK`), compute peppered hash in memory, **strip raw PIN immediately**, and delegate to commit/ack/reveal handlers.  
**Auth:** `X-Signature` HMAC + `mTLS` · **Rate Limit:** `12 req/min` per sender HMAC (`R-08`).

Request:
```json
{
  "provider_msg_id": "exo_20261222_99182",
  "sender_hmac": "a8f3d901c2b7e5f61234567890abcdef1234567890abcdef1234567890abcdef",
  "body": "RS2 21.8832 84.9381 M2 H0 B1 U1 849217",
  "received_at": "2026-12-22T17:40:00Z"
}
```
Response (`202 Accepted`):
```json
{
  "frame_type": "2G_TXT",
  "ascii_bytes": 38,
  "gsm7_septets": 38,
  "pin_stripped": true,
  "incident_id": "OD-SNG-26-08841",
  "status": "COMMITTED",
  "outbound_receipt": "RS2|CR|396cfedb44971d30c330a335|21.8832,84.9381|2M2KC6K2TM|M2|H0|B1|U1|T6b2ab5f0"
}
```
Errors: `400 ERR_INVALID_FRAME`, `401`, `429 ERR_RATE_LIMITED`.

---

### `API-03` — `POST /v2/routing/etdc`
Rank candidate hospitals using deterministic non-ML **`ETDC` (`M-01`)** with the Dec 2026 `108` secondary-transfer-ban guardrail.  
**Auth:** `Bearer JWT (CAD_108 | ADMIN)` · **Rate Limit:** `60 req/min`.

Request:
```json
{
  "incident_id": "OD-SNG-26-08841",
  "lat": 21.8832,
  "lon": 84.9381,
  "district_code": "SNG",
  "triage_flags": { "M": "M2", "H": "H0", "B": "B1", "U": "U1" },
  "stale_override_pct": 0.0,
  "speed_mult": 1.0
}
```
Response (`200 OK` — exact NH-143 worked example):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "mdsw_boundary": "logistics_only",
  "hard_gate_applied": ["has_ct_24x7", "trauma_team"],
  "routing_source": "corridor_matrix_fallback",
  "recommended_hospital_id": "JPRKL01",
  "summary_line": "SKIP CHC Lahunipara (No CT). -> JP Hospital Rourkela (81m ETDC, 128-slice CT, GJAY, ACK)",
  "candidates": [
    {
      "hospital_id": "JPRKL01",
      "name": "JP Hospital, Dandiapali",
      "drive_min": 75.0,
      "ct_queue_min": 6.0,
      "second_xfer_min": 0.0,
      "admin_min": 0.0,
      "etdc_min": 81.0,
      "freshness_weight": 1.0,
      "decision": "WINNER",
      "skip_reason": null,
      "is_simulated_seed": true
    },
    {
      "hospital_id": "RGHRKL1",
      "name": "RGH / Hi-Tech Campus",
      "drive_min": 70.0,
      "ct_queue_min": 38.0,
      "second_xfer_min": 0.0,
      "admin_min": 18.0,
      "etdc_min": 126.0,
      "freshness_weight": 0.92,
      "decision": "BACKUP_2",
      "skip_reason": "UNACKED_HIGH_CT_QUEUE",
      "is_simulated_seed": true
    },
    {
      "hospital_id": "CHCLAHN",
      "name": "CHC Lahunipara",
      "drive_min": 6.0,
      "ct_queue_min": 10.0,
      "second_xfer_min": 115.0,
      "admin_min": 15.0,
      "etdc_min": 146.0,
      "freshness_weight": 0.95,
      "decision": "REJECT",
      "skip_reason": "NO_CT_24X7_108_XFER_BAN_TRAP",
      "is_simulated_seed": true
    }
  ]
}
```
Errors: `401`, `404 ERR_NOT_FOUND`, `422`, `503`.

---

### `API-04` — `POST /v2/hospitals/{id}/ack`
`Arogya Mitra` (PMAM) 1-tap accept/decline (`90s` web SLA / `180s` SMS cascade).  
**Auth:** `Bearer JWT (PMAM)` or `X-Signature` (SMS `AK` bridge) · **Rate Limit:** `30 req/min`.

Request:
```json
{
  "incident_id": "OD-SNG-26-08841",
  "decision": "ACCEPTED",
  "channel": "WEB",
  "ct_available": true,
  "icu_free": 4,
  "ot_ready": true,
  "gjay_active": true,
  "pmrahat_active": true,
  "decline_reason_code": null
}
```
Response (`200 OK`):
```json
{
  "offer_id": "b1f4c6a8-12e3-4d9a-8c7b-0a1b2c3d4e5f",
  "hospital_id": "JPRKL01",
  "status": "ACCEPTED",
  "ak_frame": "RS2|AK|OD-SNG-26-08841|JPRKL01|CT:Y|IC:4|OT:Y|GJ:Y|PK:Y|T6b2ab64a",
  "ack_latency_s": 90,
  "sla_target_s": 90,
  "acked_at": "2026-12-22T17:41:30Z"
}
```
Errors: `401`, `403`, `404`, `409` (offer already expired/decided), `422`.

---

### `API-05` — `POST /v2/hospitals/{id}/pulse`
1-tap shift heartbeat resetting the 4-hour TTL freshness decay (`F-06`, `R-01`).  
**Auth:** `Bearer JWT (PMAM)` · **Rate Limit:** `12 req/hr` per hospital.

Request:
```json
{ "has_ct_24x7": true, "icu_free": 4, "ct_queue_min": 6, "blood_bank_ok": true }
```
Response (`200 OK`):
```json
{
  "hospital_id": "JPRKL01",
  "last_pulse_at": "2026-12-22T17:41:30Z",
  "ttl_expires_at": "2026-12-22T21:41:30Z",
  "freshness_weight": 1.0,
  "trust_score": 0.94
}
```

---

### `API-06` — `POST /v2/incidents/{id}/reveal`
Atomic single-use `Rah-Veer` reveal (`reveal_tries ≤ 5`, enforces `5/yr` cap via `msisdn_hmac`).  
**Auth:** `Bearer JWT (PMAM | CAD_108)` over TLS desk primary · **Rate Limit:** `10 req/min` per incident.

Request (`Mode A` example — production adds `K_srv` server-side):
```json
{
  "mode": "MODE_A_2G",
  "pin_6": "849217",
  "salt_64b": null,
  "helper_ref_token": "rv_tok_masked_9921"
}
```
Response (`200 OK`):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "reveal_state": "REVEALED",
  "claim_id": "d4e5f6a7-89b0-4c1d-9e2f-3a4b5c6d7e8f",
  "dec_status": "PENDING_DEC",
  "year_seq": 1,
  "year_cap_limit": 5,
  "sla_due_at": "2026-12-24T17:45:00Z",
  "auth_window_hr": 48
}
```
Errors: `403 ERR_REVEAL_MISMATCH`, `409 ERR_ALREADY_REVEALED`, `423 ERR_REVEAL_LOCKED` (tries==5), `429`.

---

### `API-07` — `POST /v2/incidents/{id}/verify-dropoff`
2-second `108` paramedic arrival check (`CT` working / gate turn-away) logging `E-06` for SHAS/CGRMS `14555` (`F-10`).  
**Auth:** `Bearer JWT (CAD_108)` · **Rate Limit:** `20 req/min`.

Request:
```json
{
  "hospital_id": "JPRKL01",
  "ct_worked": true,
  "turned_away": false,
  "notes_code": null
}
```
Response (`201 Created`):
```json
{
  "verif_id": "f0e1d2c3-b4a5-4968-8776-655443322110",
  "reroute_triggered": false,
  "shas_cgrms_flag": false,
  "submitted_at": "2026-12-22T19:05:12Z"
}
```
*(If `turned_away: true`, returns `"reroute_triggered": true`, `"shas_cgrms_flag": true`, and `"backup_hospital_id": "RGHRKL1"`.)*

---

### `API-08` — `POST /v2/edar/{id}/authenticate`
Police Station SI authenticates crash inside `24h` (`AMBER`) or `48h` (`RED`) SLA window (`F-09`).  
**Auth:** `Bearer JWT (POLICE_SI)` · **Rate Limit:** `30 req/min`.

Request:
```json
{
  "station_code": "PS:LAHN",
  "edar_ref_id": "eDAR-OD-SNG-2026-00412",
  "scene_corroborated": true,
  "notes": "2W vs tipper confirmed at NH-143 Rajamunda"
}
```
Response (`200 OK`):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "edar_status": "AUTHENTICATED",
  "authenticated_at": "2026-12-23T01:02:14Z",
  "pmrahat_days_2_to_7": "UNLOCKED",
  "rahveer_dec_queue": "READY"
}
```

---

### `API-09` — `GET /v2/fhir/{id}/bundle`
Export minimized NRCeS `FHIR R4 (4.0.1)` `Bundle` (`Composition` + `Location` + `Patient` Temp-UUID + `Organization` + `Observation` + `Provenance`) plus companion `edar_draft` & `tms2_draft` objects (`F-08`). **`commit_hash` and `msisdn_hmac` are excluded (`DPDP`).**  
**Auth:** `Bearer JWT (PMAM | ER_VIEW | POLICE_SI | NHM_AUDIT)` · **Rate Limit:** `30 req/min`.

Response (`200 OK` truncated preview; full schema in `api/openapi.yaml`):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "fhir_bundle": {
    "resourceType": "Bundle",
    "type": "document",
    "identifier": { "system": "urn:odisha:rahat-setu:incident", "value": "OD-SNG-26-08841" },
    "entry": [
      { "resource": { "resourceType": "Composition", "status": "preliminary", "title": "Pre-Arrival & Intake Logistics Summary (Non-Diagnostic)" } },
      { "resource": { "resourceType": "Patient", "identifier": [{ "system": "urn:odisha:temp-uuid", "value": "7c9e6679-7425-40de-944b-e07fc1f90ae7" }] } },
      { "resource": { "resourceType": "Location", "position": { "latitude": 21.8832, "longitude": 84.9381 }, "description": "DIGIPIN 2M2-KC6-K2TM" } }
    ]
  },
  "edar_draft": { "Accident_ID": "OD-SNG-26-08841", "digipin": "2M2-KC6-K2TM", "auth_window_hr": 48, "police_auth": "AUTHENTICATED" },
  "tms2_draft": { "Treatment_ID": "TMS-DRAFT-08841", "gjay_hosp_code": "JPRKL01", "cap_inr": 150000, "days": 7 }
}
```

---

### `API-10` — `GET /v2/audit/{id}/timeline`
Verify hash chain (`prev_hash` → `payload_hash`) and return ordered `E-04` events (`F-14`).  
**Auth:** `Bearer JWT (NHM_AUDIT | POLICE_SI | ADMIN)` · **Rate Limit:** `30 req/min`.

Response (`200 OK`):
```json
{
  "incident_id": "OD-SNG-26-08841",
  "chain_valid": true,
  "event_count": 4,
  "events": [
    {
      "seq_id": 101,
      "actor_role": "GW_2G",
      "event_type": "INCIDENT_COMMITTED",
      "payload_hash": "0b1c...",
      "prev_hash": "0000000000000000000000000000000000000000000000000000000000000000",
      "recorded_at": "2026-12-22T17:40:02Z"
    }
  ]
}
```

---

### `API-11` — `GET /v2/hospitals`
List seeded Sundargarh (`SNG`) / Khordha (`KHD`) hospitals with live freshness status.  
**Query Params:** `district_code`, `has_ct_24x7`, `limit` (`default 25`), `cursor`.  
**Auth:** `Bearer JWT (CAD_108 | PMAM | ER_VIEW | NHM_AUDIT | ADMIN)` · **Rate Limit:** `60 req/min`.

Response (`200 OK`):
```json
{
  "items": [
    {
      "hospital_id": "JPRKL01",
      "name": "JP Hospital, Dandiapali",
      "district_code": "SNG",
      "ownership": "GJAY_PVT",
      "lat": 22.2271,
      "lon": 84.8536,
      "has_ct_24x7": true,
      "trauma_team": true,
      "icu_free": 4,
      "ct_queue_min": 6,
      "gjay_empanelled": true,
      "pmrahat_active": true,
      "freshness_weight": 1.0,
      "trust_score": 0.94,
      "is_simulated_seed": true
    }
  ],
  "next_cursor": null
}
```

---

### `API-12` — `GET /v2/health`
Liveness, DB connectivity, schema revision, and regulatory boundary assertion.  
**Auth:** Public · **Rate Limit:** `120 req/min`.

Response (`200 OK`):
```json
{
  "status": "ok",
  "version": "2.1.0",
  "db_backend": "sqlite",
  "db_ok": true,
  "mdsw_boundary": "logistics_only",
  "simulated_seed_active": true,
  "timestamp": "2026-12-22T17:45:00Z"
}
```

---

## 3. Outbound Webhooks (`v1` Pilot)
- **`SL` Police SLA Nudge:** Fires at `T-6h` before `sla_due_at` if `edar_status == 'PENDING'`, sending the exact `62B` (`69` septet) `SL` frame over TRAI DLT transactional SMS (`POST` to aggregator webhook).
- **SHAS / CGRMS `14555` Alert Hook:** Fires when `E-06.turned_away == true` or hospital `DECLINE` rate exceeds `20%` over 30 days (`R-03`).
- **Odia Family Care-Location Card (`F-15`):** Fires immediately after `API-04` `ACCEPTED` state (`sms:` transactional template, zero diagnosis).
