# THREAT_MODEL — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Security Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [SECURITY_ARCHITECTURE](SECURITY_ARCHITECTURE.md) · [PRIVACY](PRIVACY.md) · [RISK_REGISTER](RISK_REGISTER.md) · [MEDICAL_DEVICE](MEDICAL_DEVICE.md) · [RUNBOOK](../05-ops/RUNBOOK.md)

---

## 1. System Data-Flow Diagram & Trust Boundaries (`TB1–TB6`)

```mermaid
flowchart LR
  subgraph TB1["TB1: Untrusted Public / 2G Telecom"]
    BYST["Bystander (P-01)<br/>2G Keypad / Missed Call"]
    APP["Rakshak / EMT PWA (P-03)<br/>Untrusted Mobile Device"]
    ATT["Adversary / Spoofer<br/>SMS Flood · Fake Crash"]
  end

  subgraph TB2["TB2: Telecom Aggregator Edge"]
    EXO["Exotel IVR / DLT SMSC<br/>In-Memory PIN Strip (R-11)"]
  end

  subgraph TB3["TB3: RAHAT-SETU Core Trust Zone (ap-south-1)"]
    WAF["WAF + mTLS/HMAC Gate"]
    CODEC["SMS Codec & DIGIPIN<br/>(services/codec)"]
    API["FastAPI Core<br/>API-01..API-12"]
    ETDC["Deterministic ETDC<br/>Router (M-01)"]
    DB[("PostgreSQL 16 + PostGIS<br/>E-01..E-10")]
    WORM[("S3 Object Lock<br/>E-04 Hash Chain")]
    KMS["Secrets Mgr + KMS<br/>K_srv · K_vel · JWT"]
  end

  subgraph TB4["TB4: Hospital Zone"]
    PMAM["Arogya Mitra Desk (P-04)<br/>ER Physician (P-05)"]
  end

  subgraph TB5["TB5: Government / Statutory Zone"]
    SI["Police SI / eDAR (P-06)"]
    NHA["TMS 2.0 / PFMS / SHAS"]
  end

  subgraph TB6["TB6: Optional External AI"]
    BHAS["Bhashini Dhruva ASR<br/>(M-02, Optional)"]
  end

  BYST -->|38B 2G-TXT / DTMF| EXO
  ATT -.SMS flood / spoof.-> EXO
  APP -->|HTTPS TLS 1.3 + JWT| WAF
  EXO -->|mTLS + HMAC API-01/02| WAF
  WAF --> CODEC --> API
  API --> ETDC --> DB
  API <--> KMS
  API --> WORM
  API -->|90s web / 180s SMS| PMAM
  PMAM -->|TLS reveal API-06| API
  API -->|T-6h SL / API-08/09| SI
  SI -.verified packet.-> NHA
  API -.opt audio only.-> BHAS
```

---

## 2. STRIDE Threat Analysis per Component

| Component (ID) | **S**poofing | **T**ampering | **R**epudiation | **I**nformation Disclosure | **D**enial of Service | **E**levation of Privilege |
|---|---|---|---|---|---|---|
| **2G Ingress / Gateway** (`F-01`, `API-02`) | Forged caller ID / fake webhook → *mTLS + carrier HMAC + IP allowlist + cell-sector cross-check* | Altered GPS or flags in transit → *TLS 1.3 + HMAC + strict GSM-7 regex* | Caller denies reporting → *`commit_hash` + carrier CDR ref (anonymous per s.134A)* | Carrier/SMSC logs raw `PIN_6` → ***In-memory PIN strip (`R-11`), zero MSISDN in `RV-SMS`*** | SMS flood drains DLT wallet → *token bucket + WAF rate limit + ASCII-only (`R-08`)* | Inject control chars / command → *strict `[A-Z0-9\|:,.\- ]+` allowlist, `<160 B`* |
| **`Rakshak` / EMT PWA** (`F-03`, `API-01`) | Stolen unlocked phone → *short 15m JWT + device OTP + revoke flag* | Modified client JS / offline queue replay → *HTTPS + `Idempotency-Key` + `UNIQUE(commit_hash)`* | EMT fakes turn-away → *GPS proximity + timestamp + `E-06` audit* | Cached incident PII on shared device → *zero victim PII stored in IndexedDB; auto-purge* | Huge JS bundle kills 2G → *CI `<50 KB` gzip hard gate* | Manipulate `role` claim in JWT → *RS256 server verify + DB `users_roles` check* |
| **Commit-Reveal Engine** (`F-04`, `API-06`) | Intercepted `H[0:24]` bearer frame → *preimage withheld; only `SHA-256(K_srv\|\|...)` on wire* | Brute-force 6-digit PIN → *`K_srv` pepper + `reveal_tries ≤ 5` → `LOCKED`* | Insider claims no hijack attempt → *every try logged to `E-04` chain* | Timing side-channel leaks PIN prefix → *`hmac.compare_digest`* | Attacker locks victim's PIN via 5 bad guesses → *requires authenticated EMT/PMAM JWT (`API-06`); DEC manual recovery* | Bypass `REVEALED` state twice → *atomic SQL `UPDATE ... WHERE reveal_state='COMMITTED'`* |
| **`ETDC` Router** (`F-05`, `API-03`) | Stale/forged hospital pulse (`API-05`) → *hospital HFR-scoped JWT + 4h TTL decay* | Altered travel matrix favors one hospital → *deterministic auditable `M-01` weights + logged `skip_reason`* | Hospital claims it never saw offer → *`E-03` `offered_at` + DLR receipt* | Exposes competitor bed counts → *RBAC hides non-assigned hospitals' raw queues* | OSRM crash stalls routing → *automatic Haversine fallback matrix* | Manipulate flags to force private bypass → *hard gates read canonical flags; logged `audit_events`* |
| **PMAM Desk** (`F-06`, `API-04`, `API-05`) | Shared ward password → *per-user OTP MFA + SMS HMAC bound to registered desk SIM* | Fake `CT:DOWN` to dodge trauma → *logged `DECLINE` → NHM monthly GJAY audit (`R-03`)* | Gate refusal denial → *paramedic `E-06` 2s check + SHAS `14555` dossier (`R-07`)* | Views another hospital's victims → *strict `hospital_id` ABAC* | Ignoring web popup → *`90s` web → `180s` SMS → auto Backup #2* | Clerk accesses Police SI `authenticate` → *RBAC forbids `API-08`* |
| **Police `eDAR` & Exports** (`F-08`, `F-09`, `API-08/09`) | Compromised SI login → *State SSO + MFA + `ps_code` scope* | Alter `tms_treatment_id` or `sla_due_at` → *immutable `E-04` hash chain* | SI denies receiving `T-6h` nudge → *`E-08` DLR log + `SL` frame audit* | Bulk dump of MLC/FHIR bundles → *case-scoped download + audit alert + no helper MSISDN in `FHIR`* | NIC `eDAR` outage blocks release → *offline signed JSON bundle (`FF_LIVE_EDAR_WRITE=false`)* | SI edits `reveal_state` or hospital cap → *DB role separation* |
| **Audit Ledger** (`F-14`, `API-10`) | Fake event injection → *server-only DB write role, advisory lock* | Retroactive row deletion/edit → *`prev_hash` SHA-256 chain + hourly S3 Object Lock `COMPLIANCE`* | Repudiating historic state → *immutable root hash anchor* | Unauthorized dump of event trail → *Auditor/SI scoped ABAC; zero raw PII in payloads* | Unbounded timeline pagination → *cursor limit `≤ 500` events/req* | SRE deletes S3 bucket → *`COMPLIANCE` lock prevents even root deletion until 180d/7y expires* |
| **Optional Bhashini ASR** (`F-13`, `M-02`, `M-03`) | Spoofed audio clip → *human confirmation + 4-tap icon override* | Adversarial noise triggers false `U1` → *strict enum whitelist + paramedic verify* | Disputed voice tag → *store only confirmed structured tags, never raw audio* | Voiceprint/bystander name leak → *discard audio in memory post-transcript* | API latency/down → *3.5s timeout + instant `4-tap icon (<6s)` fallback* | Prompt injection if v2 adds LLM → *zero LLM agency (`LLM06:2025`)* |

---

## 3. Exact `v1 vs v2.1` Attack Matrix (Blueprint-Verified, 7 Rows)

- **`Mode A` (2G / IVR):** `H = SHA-256(K_srv || MSISDN || geo || ts || PIN_6)` *(public test vector without `K_srv` documented in [`rahat-setu-v2-blueprint.md`](../../../rahat-setu-v2-blueprint.md); production always adds 256-bit `K_srv`!)*
- **`Mode B` (`Rakshak` App):** `H = SHA-256(MSISDN || geo || ts || salt_64b)`

| # | Attack Scenario | Why `v1` Fails | `v2.1` Defence | Residual Risk |
|---|---|---|---|---|
| **1** | **Bearer / SMS Hijack** | Forwarded HMAC token lets an attacker steal the **`₹25,000` `Rah-Veer`** payout | Only truncated **`H[0:24]`** travels pre-arrival; full preimage stays withheld until single-use atomic reveal (`API-06`) | **Low** — requires eavesdropping *both* initial 2G keypad entry and physical TLS desk reveal |
| **2** | **Replay / Double Claim** | Same crash or SMS frame replayed twice to mint two `Rah-Veer` claims | `UNIQUE(commit_hash)` + atomic state transition (`COMMITTED → REVEALED`) + spatiotemporal dedupe **`(±500 m, ±15 min)`** | **Low** — duplicate near-simultaneous witnesses merge into shared split-reward review (`Rah-Veer` allows equal split) |
| **3** | **6-Digit PIN Brute Force** | Unsalted/unpeppered `SHA-256` of `10⁶` PINs cracks offline in milliseconds | **256-bit server pepper `K_srv`** (in KMS/Secrets Manager) + **`reveal_tries ≤ 5` → `LOCKED`** + authenticated JWT required | **Low** — offline search impossible without `K_srv`; online capped at 5 attempts (`0.0005%` guess odds) |
| **4** | **Staged Fake Crash** | Colluding bystander + insider fire fake SMS webhook for cash payout | **3-party quorum** (helper + ER intake + police `eDAR` authentication) + **`msisdn_hmac` `5/yr` cap** + DEC review | **Medium** — collusive *real* ER+PS+helper triad cannot be stopped purely by software (`Rule 02` disclosed!) |
| **5** | **GPS Spoofing** | Fake rural coords redirect ambulance or spoof NH-143 crash location | Cross-check **cell-sector location** (`Mode A` telecom metadata) & **`108` CAD GPS** + `DIGIPIN` sanity fence | **Low–Med** — rural macro-cells are 1–5 km wide; flags large mismatches (`>5 km`) for voice confirm |
| **6** | **`CT:DOWN` Gaming** | Private GJAY hospital toggles CT unavailable to dodge severe uninsured/complex trauma | Every **`DECLINE`** & paramedic **`CT:DOWN`** (`API-07`) logged immutably → **monthly NHM/SHAS GJAY empanelment audit** | **Medium** — genuine maintenance downtime vs gaming requires periodic physical CDMO spot checks |
| **7** | **SMS Flood / DoS** | Bot flood sends thousands of inbound/outbound messages draining DLT wallet | **Operator-level rate limit + token bucket + ASCII GSM-7 `<160 B` only** + daily `₹` budget circuit breaker (`R-08`) | **Low** — extreme volumetric carrier attack mitigated by Exotel/WAF upstream throttling |

---

## 4. Additional Abuse Cases

1. **Bystander Harassment / Identity Scraping:** Police/hospital clerk tries to query a helper's phone number pre-payout. **Defence:** `msisdn_hmac` is one-way; raw MSISDN is **excluded** from `FHIR R4` bundle (`API-09`) and `eDAR` draft until helper opts in for PFMS payout via DigiLocker/DEC (`MV Act s.134A`).
2. **SMSC / Telecom Operator Insider Reads `2G-TXT` (`R-11`):** In raw 2G SMS, the carrier transiently carries the 38-byte frame containing `PIN_6`. **Mitigation:** Honest disclosure! `Mode A` strips PIN in gateway memory immediately after hashing; **`Mode B` (`Rakshak` PWA) keeps `salt_64b` fully client-side over TLS 1.3** so carriers never see any secret. High-value repeat rescuers are steered to `Mode B`.
3. **Scraping Hospital Capacity Directory (`API-11`):** Automated scraper polls `GET /v2/hospitals` aggressively. **Defence:** Authenticated dispatch roles only for live `ct_queue_min`/`icu_free`; public map exposes coarse readiness bands only + WAF rate limit.
4. **Denial-of-Wallet via Optional Bhashini Audio Loop:** Spamming 30s audio uploads. **Defence:** `FF_BHASHINI_ASR` gated behind authenticated session + `max_audio_sec = 30` + circuit breaker (`LLM10:2025`).

---

## 5. Residual Risk Acceptance

Residual risks that cannot be reduced to zero by software alone — **(a) collusive physical staged crashes (`#4`), (b) physical hospital gate refusal (`R-07`), (c) zero-bar RF dead zones (`R-02`), and (d) carrier-side transient SMS visibility (`R-11`)** — are **explicitly disclosed in README, Pitch Deck, Video (`Rule 02`)**, and accepted with governance/operational controls documented in [RISK_REGISTER.md](RISK_REGISTER.md).
