# USER_STORIES — Epics & Gherkin Acceptance Criteria (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Product & Backend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](PRD.md) · [FEATURES](FEATURES.md) · [BACKLOG](../08-project/BACKLOG.md) · [TESTING](../03-engineering/TESTING.md)

**Estimate Key:** `S` = ≤2h · `M` = 2–6h · `L` = 6–12h (calibrated for 3-person 95.5h sprint).  
**Release Tag:** `MVP` = Hackathon (freeze H72) · `v1` = 90-day pilot · `v2` = 6–12 month roadmap.

---

## Epic Overview

| Epic | Name | Features | Stories | Release |
|---|---|---|---|---|
| **EP-01** | Zero-Friction 2G & Field Trigger | `F-01`, `F-02`, `F-03`, `F-13` | `US-01`–`US-05`, `US-21` | `MVP` (`F-13` Could) |
| **EP-02** | Anti-Hijack `Rah-Veer` Commit-Reveal | `F-04` | `US-06`, `US-07`, `US-18` | `MVP` |
| **EP-03** | Capability-Gated `ETDC` Routing & Desk ACK | `F-05`, `F-06`, `F-10` | `US-08`–`US-12`, `US-15` | `MVP` (`F-10` Should) |
| **EP-04** | Zero-Biometric `PM-RAHAT`, `FHIR R4` & `eDAR` SLA | `F-07`, `F-08`, `F-09`, `F-15` | `US-13`, `US-14`, `US-16`, `US-17`, `US-23` | `MVP` (`F-15` Should) |
| **EP-05** | Demo Race, Monte Carlo & Tamper-Evident Audit | `F-11`, `F-12`, `F-14` | `US-19`, `US-20`, `US-22` | `MVP` |
| **EP-06** | Phase-2 Staging, Volunteers & Dead-Zone Mesh | `F-16`, `F-17`, `F-18` | `US-24` | `v2` |

---

## `EP-01` — Zero-Friction 2G & Field Trigger

### `US-01` — Parse 2G ASCII SMS Crash Trigger *(Priority: Must · Est: M · Feature: `F-01` · API: `API-02` · MVP)*
**As a** rural bystander (`P-01`) with a 2G keypad phone,  
**I want** to send a short ASCII SMS containing crash location, flags, and my self-chosen 6-digit PIN,  
**so that** an ambulance is dispatched without needing a smartphone, mobile data, or Aadhaar at the scene.
```gherkin
Feature: 2G SMS Crash Ingress
  Scenario: Valid 38-byte 2G-TXT frame received
    Given the inbound webhook receives "RS2 21.8832 84.9381 M2 H0 B1 U1 849217"
    When API-02 processes the message with gateway server pepper K_srv
    Then it returns HTTP 201 with an incident_id and 80-byte CR frame payload
    And incidents.commit_hash equals SHA-256(K_srv || MSISDN || geo || ts || PIN_6)
    And the raw PIN "849217" does NOT appear in E-01, E-04, E-08, or server logs

  Scenario: Duplicate crash SMS from nearby callers within 15 minutes
    Given an incident exists at (21.8832, 84.9381) created 6 minutes ago
    When a second valid 2G-TXT frame arrives from (21.8845, 84.9390)
    Then API-02 attaches it to the existing incident_id instead of spawning a duplicate dispatch
```

### `US-02` — Encode & Verify 4m×4m `DIGIPIN` *(Priority: Must · Est: S · Feature: `F-02` · MVP)*
**As a** `108` dispatcher or Police SI (`P-06`),  
**I want** every crash coordinate encoded as a canonical India Post `DIGIPIN`,  
**so that** rural highway spots without street addresses are pinpointed to 4m×4m accuracy.
```gherkin
Feature: DIGIPIN Encoding and Decoding
  Scenario: Official reference vector and NH-143 vectors match
    Given the official Dak Bhawan coordinate and NH-143 coordinates for Lahunipara and Rajamunda
    When the DIGIPIN encoder runs
    Then outputs match "39J-49L-L8T4", "2M2-KC6-K2TM", and "2M2-K39-JPPP" respectively
    And the CR wire frame stores the 10-character unhyphenated form "2M2KC6K2TM"

  Scenario: Out-of-bounds coordinate rejected
    Given coordinates (0.0, 0.0) outside India's DIGIPIN grid
    When encoding is requested
    Then the API returns HTTP 422 with error code "DIGIPIN_OUT_OF_BOUNDS"
```

### `US-03` — Handle Missed-Call / Odia IVR Simulation *(Priority: Must · Est: M · Feature: `F-01` · MVP sim / v1 Exotel)*
**As a** low-literacy Odia-speaking bystander (`P-01`),  
**I want** a missed call to trigger a 3-key Odia IVR callback (`1`=2W/head, `2`=bleed, `3`=unconscious) returning a 6-digit PIN receipt,  
**so that** I can alert emergency services without typing a single character.
```gherkin
Feature: Missed-Call and 3-Key Odia IVR Flow
  Scenario: Caller presses DTMF keys 1, 2, 3
    Given a simulated Exotel missed-call event from "+919876543210"
    When DTMF sequence "1,2,3" is submitted
    Then triage flags resolve to M2=1, H0=1, B1=1, U1=1 (non-diagnostic reported flags)
    And caller receives receipt PIN (6 digits) with s.134A anonymity assurance message
```

### `US-04` — Submit Offline 4-Icon Field PWA Alert *(Priority: Must · Est: M · Feature: `F-03` · MVP)*
**As a** repeat `Rakshak` volunteer or `108` EMT (`P-03`),  
**I want** a pre-cached `<50 KB` 4-icon PWA that works offline and falls back to `sms:`,  
**so that** I can trigger a crash report in under 6 seconds even without 4G data.
```gherkin
Feature: Offline 4-Icon Field PWA
  Scenario: Trigger alert with network disconnected
    Given the Field PWA is previously cached via Service Worker (gzipped bundle < 50 KB)
    And the device is offline
    When the user selects icons M2, H0, B1, U1 and taps "Send Alert"
    Then the PWA composes a valid 38-byte 2G-TXT frame and launches an sms: intent
    And records the event in local IndexedDB outbox for sync when online
```

### `US-05` — Recover from Offline/Failed Voice Input *(Priority: Could · Est: S · Feature: `F-03`, `F-13` · MVP)*
**As a** responder beside noisy highway traffic,  
**I want** automatic fallback to the 4-tap icons if voice capture times out or fails,  
**so that** noise never blocks my emergency report.
```gherkin
Feature: Voice-to-Icon Graceful Fallback
  Scenario: Bhashini adapter exceeds 3s timeout
    Given voice recording is active while online
    When the ASR adapter fails or takes > 3000 ms
    Then the UI transitions immediately to the 4-tap icon panel within 300 ms
    And preserves previously captured GPS and DIGIPIN values
```

### `US-21` — Benchmark Odia ASR Under Highway Noise *(Priority: Could · Est: M · Feature: `F-13` · Model: `M-02`, `M-03` · MVP Could)*
**As a** CoERS reviewer (`Rule 02`),  
**I want** reproducible WER metrics for optional Odia ASR (`M-02`) on clean vs noisy highway speech,  
**so that** limitations of voice AI are disclosed transparently.
```gherkin
Feature: Optional Odia ASR Noise Evaluation
  Scenario: Run WER evaluation bench
    Given clean and synthetic truck-noise Odia audio fixtures
    When the eval harness runs M-02 (or recorded mock fixtures offline)
    Then it outputs separate clean vs noisy WER and never claims diagnostic accuracy
```

---

## `EP-02` — Anti-Hijack `Rah-Veer` Commit-Reveal

### `US-06` — Reject Copied Hash / Tampered Reveal *(Priority: Must · Est: M · Feature: `F-04` · API: `API-01`, `API-06` · MVP)*
**As a** Good Samaritan (`P-01`),  
**I want** pre-arrival messages to carry only a truncated commitment hash `H[0:24]` requiring my secret PIN for a single-use reveal,  
**so that** no SMS forwarder or clerk can hijack my `₹25,000 Rah-Veer` receipt.
```gherkin
Feature: Commit-Reveal Anti-Hijack Integrity
  Scenario: Attacker replays truncated hash without secret PIN
    Given incident "OD-SNG-26-08841" has state COMMITTED with H[0:24] in transit
    When an attacker calls POST /v2/incidents/OD-SNG-26-08841/reveal with PIN "000000"
    Then the API returns HTTP 403 "INVALID_PREIMAGE"
    And reveal_tries increments by 1 and an audit_events row is chained

  Scenario: Five consecutive wrong PIN attempts lock reveal
    Given reveal_tries equals 4
    When a 5th invalid reveal attempt arrives
    Then reveal_state transitions atomically to "LOCKED"
    And subsequent attempts return HTTP 423 "REVEAL_LOCKED" without blocking victim care
```

### `US-07` — Execute Atomic Single-Use `Rah-Veer` Reveal *(Priority: Must · Est: S · Feature: `F-04` · API: `API-06` · MVP)*
**As a** `108` EMT or `Arogya Mitra` (`P-04`) over TLS,  
**I want** a valid PIN reveal to succeed exactly once and start the claim + `eDAR` linkage,  
**so that** duplicate claims for the same crash are impossible.
```gherkin
Feature: Single-Use Atomic Reveal
  Scenario: Valid PIN reveals commitment once
    Given incident "OD-SNG-26-08841" is COMMITTED with PIN "849217"
    When EMT/PMAM submits valid PIN via TLS POST /v2/incidents/OD-SNG-26-08841/reveal
    Then HTTP 200 returns reveal_state="REVEALED" and creates rahveer_claims row (E-05)
    And a second reveal call with the same valid PIN returns HTTP 409 "ALREADY_REVEALED"
```

### `US-18` — Enforce `5/yr` `Rah-Veer` Velocity Cap *(Priority: Must · Est: S · Feature: `F-04` · Entity: `E-05` · MVP)*
**As a** state transport auditor (`R-04`),  
**I want** claims hashed by `msisdn_hmac` capped at 5 payouts per calendar year,  
**so that** collusive staged-crash rings cannot drain the `Rah-Veer` fund.
```gherkin
Feature: Annual Rah-Veer Velocity Cap
  Scenario: 6th claim in same calendar year flagged for DEC
    Given msisdn_hmac already has 5 verified claims in 2026
    When a 6th valid commit-reveal occurs for the same msisdn_hmac
    Then rahveer_claims.dec_status is set to "CAP_EXCEEDED_HOLD" (not auto-approved)
    And raw MSISDN is never stored in plain text
```

---

## `EP-03` — Capability-Gated `ETDC` Routing & Desk ACK

### `US-08` — Reject Non-CT Clinic Under Dec 10 Transfer Ban *(Priority: Must · Est: M · Feature: `F-05` · API: `API-03` · Model: `M-01` · MVP)*
**As a** `108` EMRI paramedic (`P-03`),  
**I want** routing to penalize CT-less clinics for critical `(U1 | B1 | M2+H0)` cases with the real secondary-transfer delay,  
**so that** I never trap a victim inside Odisha's Dec 10, 2026 prohibited `108` secondary transfer.
```gherkin
Feature: Capability-Gated ETDC Routing
  Scenario: NH-143 Lahunipara critical crash (M2, H0, B1, U1)
    Given CHC Lahunipara (drive 6m, has_ct_24x7=false), RGH/Hi-Tech (drive 70m, queue 38m, un-ACKed 18m), and JP Hospital (drive 75m, queue 6m, ACKed 0m)
    When POST /v2/routing/etdc runs for flags M2,H0,B1,U1
    Then CHC Lahunipara incurs T_2nd_xfer=+115m (ETDC=146m) with skip_reason="NO_CT_108_TRANSFER_TRAP"
    And JP Hospital ranks #1 (ETDC=81m) ahead of RGH/Hi-Tech (ETDC=126m)
```

### `US-09` — Decay Stale Hospital Freshness After 4h *(Priority: Must · Est: S · Feature: `F-05`, `F-06` · Risk: `R-01` · MVP)*
**As a** `108` paramedic (`P-03`),  
**I want** hospitals missing a heartbeat for >4 hours to show an explicit `STALE` warning and score penalty,  
**so that** I do not drive 75 minutes toward an unverified 2 AM outage.
```gherkin
Feature: 4-Hour Heartbeat Freshness Decay
  Scenario: Hospital last_pulse_at is 5 hours old
    Given hospital "RGH01" has last_pulse_at = NOW() - 5h
    When API-11 or API-03 executes
    Then freshness_state equals "STALE" and voice_confirm_required equals true
    And routing applies an unverified-capacity penalty recorded in skip_reason
```

### `US-10` — Expose Queue/Speed Sensitivity Calculations *(Priority: Must · Est: S · Feature: `F-05` · MVP)*
**As a** technical judge inspecting `Rule 02`,  
**I want** `ETDC` sensitivity deltas displayed transparently when backup hospital queue changes (`0m / 18m / 38m`),  
**so that** claims are never cherry-picked for a single optimistic scenario.
```gherkin
Feature: ETDC Queue Sensitivity
  Scenario: User toggles RGH queue in API-03 or Dispatch Race UI
    Given RGH queue is set to 18m (moderate) or 0m (zero)
    Then JP Hospital margin updates dynamically to "-25m (81 vs 106)" or "-7m (81 vs 88)"
```

### `US-11` — `Arogya Mitra` 1-Tap ACK & SMS Cascade *(Priority: Must · Est: M · Feature: `F-06` · API: `API-04` · MVP)*
**As a** 24×7 `Arogya Mitra` (`P-04`),  
**I want** to tap `ACCEPT` or `DECLINE` on a pre-arrival card within `90s` (web) or reply via `65 B` `AK` SMS (`180s`),  
**so that** my ER stays prepared with zero extra clicks for nurses and zero failed offers.
```gherkin
Feature: PMAM 1-Tap Acknowledgement and Cascade
  Scenario: Web ACK succeeds within 90s
    Given an active offer for "JPRKL01" in status OFFERED
    When PMAM posts API-04 { decision: "ACCEPTED", ct_ready: true, icu_free: 4 }
    Then dispatch_offers.status becomes "ACCEPTED" and acked_at is populated
    And API-04 also accepts the equivalent 65-byte RS2|AK SMS frame via API-02

  Scenario: Unanswered offer cascades after timeout
    Given offer #1 receives no ACK within 90s web / 180s SMS window
    Then offer #1 transitions to "EXPIRED" and offer #2 is auto-dispatched to backup #2
```

### `US-12` — 1-Tap Shift Pulse & Logged `CT:DOWN` Decline *(Priority: Must · Est: S · Feature: `F-06` · API: `API-05` · MVP)*
**As an** NHM GJAY auditor (`R-03`),  
**I want** every hospital decline (`CT_DOWN`, `NO_ICU`, `NO_SURGEON`) logged with timestamp and actor,  
**so that** chronic trauma-dodging by private empanelled hospitals is auditable.
```gherkin
Feature: Pulse Heartbeat and Decline Audit
  Scenario: Hospital declines offer citing CT_DOWN
    When PMAM submits DECLINE with reason "CT_DOWN"
    Then hospitals.has_ct_24x7 updates temporarily to false (4h TTL or reset on pulse)
    And an immutable audit_events row tags "HOSPITAL_DECLINE_CT_DOWN" for monthly NHM audit
```

### `US-15` — 2-Second Paramedic Drop-Off Verification *(Priority: Should · Est: S · Feature: `F-10` · API: `API-07` · MVP)*
**As a** `108` EMT (`P-03`),  
**I want** to confirm `CT Worked?` and `Turned Away?` in 2 taps at drop-off,  
**so that** false hospital readiness or gate refusals trigger instant reroute and `14555` accountability.
```gherkin
Feature: Paramedic Drop-Off Verification
  Scenario: Hospital turns victim away despite ACCEPT status
    When EMT submits API-07 { ct_worked: false, turned_away: true, notes_code: "GATE_REFUSED" }
    Then paramedic_verifications (E-06) logs the mismatch
    And hospitals.trust_score decrements, backup #2 reroute triggers, and GRIEVANCE_14555_DRAFT is queued
```

---

## `EP-04` — Zero-Biometric `PM-RAHAT`, `FHIR R4` & `eDAR` SLA

### `US-13` — Admit Victim Without Biometrics or Deposit *(Priority: Must · Est: S · Feature: `F-07` · MVP)*
**As an** unconscious 2W victim (`P-02`),  
**I want** immediate cashless `PM-RAHAT` stabilization via a `Temp-UUID → ABHA` record with zero biometric gate check,  
**so that** facial injuries or lack of ID never delay life-saving care.
```gherkin
Feature: Zero-Biometric Arrival Admission
  Scenario: Unidentified unconscious victim arrives
    When PMAM accepts arrival with NO Aadhaar, NO ABHA, and NO biometric token
    Then the system creates an active Temp-UUID linked to incident_id
    And displays "PM-RAHAT: ₹1.5L/7d ELIGIBLE — BIOMETRIC EXEMPT" with deposit field hidden
```

### `US-14` — Export Pre-Filled `FHIR R4` + `eDAR` + `TMS 2.0` Bundle *(Priority: Must · Est: M · Feature: `F-08` · API: `API-09` · MVP)*
**As an** `Arogya Mitra` (`P-04`) or SI (`P-06`),  
**I want** one downloadable JSON bundle aligned with NRCeS `FHIR R4`, `eDAR`, and `TMS 2.0`,  
**so that** nobody re-types `DIGIPIN`, timestamps, or hospital codes across 3 government portals.
```gherkin
Feature: Unified FHIR R4 / eDAR / TMS 2.0 Bundle Export
  Scenario: Request bundle for revealed incident
    When GET /v2/fhir/OD-SNG-26-08841/bundle is called
    Then response is valid FHIR R4 (4.0.1) containing Composition, Location, Encounter, Organization, Observation, Provenance, Task
    And helper fields (MSISDN, msisdn_hmac, commit_hash, PIN) are strictly ABSENT from the JSON
```

### `US-16` — Display Live `24h/48h eDAR` Police SLA Countdown *(Priority: Must · Est: M · Feature: `F-09` · MVP)*
**As a** Police SI (`P-06`),  
**I want** a prioritized `RED (48h)` / `AMBER (24h)` countdown table with `DIGIPIN` and pre-filled `TMS 2.0` ID plus a `T-6h` `62 B` SMS nudge,  
**so that** I never miss the `PM-RAHAT` authentication window.
```gherkin
Feature: Live 24h/48h eDAR SLA Clock
  Scenario: T-6h threshold crossed for pending RED case
    Given incident severity_tier="RED" (48h window) with edar_status="PENDING"
    When remaining time drops to <= 6 hours
    Then row highlights RED and emits outbound SL frame (62 B):
      "RS2|SL|OD-SNG-26-08841|PS:LAHN|LV:RED|REM:06H|EDAR:PEND|AUTH:1"
```

### `US-17` — Authenticate `eDAR` Packet in 2 Minutes *(Priority: Must · Est: S · Feature: `F-09` · API: `API-08` · MVP)*
**As a** Police SI (`P-06`),  
**I want** to click `Authenticate` after a quick spot check (or `Hold for Review` if suspicious),  
**so that** `PM-RAHAT` Days 2–7 cashless coverage unlocks and genuine `Rah-Veer` claims proceed to DEC.
```gherkin
Feature: Police SI Authentication
  Scenario: SI authenticates valid pending eDAR packet
    When authenticated SI posts API-08 { decision: "AUTHENTICATED" }
    Then edar_packets.authenticated_at is recorded and edar_status transitions to "AUTHENTICATED"
    And SLA countdown stops and rahveer_claims advances to "READY_FOR_DEC"
```

### `US-23` — Preview Localized Family Care-Location SMS *(Priority: Should · Est: S · Feature: `F-15` · MVP)*
**As a** crash victim's mother (`P-02`),  
**I want** an Odia SMS naming the exact destination hospital, landmark, and `PM-RAHAT` helpline,  
**so that** I travel straight to the right bay without borrowing cash for deposits.
```gherkin
Feature: Family Odia SMS Care-Location Card
  Scenario: Destination hospital accepted
    When offer status transitions to "ACCEPTED"
    Then UI generates preview SMS cards in Odia, Hindi, and English containing hospital name, DIGIPIN, and 14555 helpline
    And zero diagnostic statements appear in the SMS body
```

---

## `EP-05` — Demo Race, Monte Carlo & Tamper-Evident Audit

### `US-19` — Run Offline Split-Screen Dispatch Race *(Priority: Must · Est: L · Feature: `F-11` · MVP)*
**As a** hackathon judge or NHM official,  
**I want** to watch `Blind Nearest` vs `RAHAT-SETU` race side-by-side offline on real NH-143 geography,  
**so that** the `65 min` transfer-trap avoidance is immediately visual and verifiable.
```gherkin
Feature: Split-Screen Dispatch Race
  Scenario: Launch demo race with zero internet
    Given bundled Sundargarh corridor GeoJSON and seeded hospitals
    When user clicks "Start Race"
    Then Left panel routes to CHC Lahunipara showing "108 Transfer Ban Trap — 146m"
    And Right panel routes to JP Hospital Rourkela showing "CT ACK'd — 81m (-65m saved)"
```

### `US-20` — Reproduce `N=1,000` Monte Carlo Failure Sweeps *(Priority: Must · Est: M · Feature: `F-12` · Entity: `E-10` · MVP)*
**As a** technical reviewer verifying `Rule 02`,  
**I want** a deterministic seeded CLI outputting JSON + PNG charts across `0%/20%/40%` stale rates and `1.0×/0.8×/0.6×` speed drops,  
**so that** every benchmark claim can be reproduced identically from the repo.
```gherkin
Feature: Reproducible Monte Carlo Benchmark
  Scenario: Fresh-clone simulation execution
    When user runs "python -m scripts.sim_benchmark --seed 42 --n 1000"
    Then sim_runs (E-10) stores exact metrics, PNG charts render, and outputs explicitly state "SIMULATED LOGISTICS PROXY"
```

### `US-22` — Verify Hash-Chained Audit Ledger Integrity *(Priority: Must · Est: S · Feature: `F-14` · API: `API-10` · MVP)*
**As a** security or compliance auditor (`CERT-In` 180d),  
**I want** `GET /v2/audit/{id}/timeline` to verify cryptographic chain linkage across every event,  
**so that** post-hoc tampering with hospital declines or police timestamps is detected instantly.
```gherkin
Feature: Tamper-Evident Audit Chain
  Scenario: Detect modified historical audit record
    Given an incident with 6 hash-chained audit_events rows
    When row #3's payload_hash is manually altered in the test DB
    Then GET /v2/audit/{id}/timeline returns chain_valid=false and broken_seq_id=3
```

---

## `EP-06` — Phase-2 Staging, Volunteers & Dead-Zone Mesh (`v2`)

### `US-24` — Document `NAADI-108`, `Bipad Bandhu` & `BIPAD-MESH` Seams *(Priority: Won't (MVP) · Est: S · Feature: `F-16`, `F-17`, `F-18` · v2)*
**As a** post-pilot Odisha planner,  
**I want** clean webhook/event schemas reserved for hotspot staging (`F-16`), `Rakshak`/`Bipad Bandhu` alerts (`F-17`), and 865 MHz LoRa dead-zone mileposts (`F-18`),  
**so that** Phase-2 expansion adds modules without rewriting the `v2` core API.
```gherkin
Feature: Phase-2 Extension Contracts
  Scenario: Extension documentation reviewed
    Given docs/03-engineering/ARCHITECTURE.md and API_SPEC.md
    Then webhook seams for F-16, F-17, and F-18 exist as non-blocking specs with zero MVP runtime dependency
```
