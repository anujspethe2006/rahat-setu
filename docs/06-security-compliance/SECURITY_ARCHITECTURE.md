# SECURITY_ARCHITECTURE — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Security Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [THREAT_MODEL](THREAT_MODEL.md) · [PRIVACY](PRIVACY.md) · [COMPLIANCE](COMPLIANCE.md) · [CICD](../05-ops/CICD.md) · [RUNBOOK](../05-ops/RUNBOOK.md)

---

## 1. Security Posture & Defence-in-Depth

RAHAT-SETU handles emergency road-crash logistics where **two opposing security failures can kill or harm citizens**: (1) **tampering / downtime / SMS flooding** stalling Golden-Hour dispatch, and (2) **identity leakage / reward hijacking** destroying bystander trust under `MV Act s.134A`.

```mermaid
flowchart LR
  subgraph L1["Layer 1: Edge & Transport"]
    TLS["TLS 1.3 (HSTS)"]
    WAF["AWS WAF + Rate Limit"]
    MTLS["Carrier/GW mTLS + HMAC"]
  end
  subgraph L2["Layer 2: Identity & Access"]
    JWT["RS256 Short-Lived JWT"]
    SSO["Police SI / eDAR OIDC"]
    RBAC["Strict RBAC + District ABAC"]
  end
  subgraph L3["Layer 3: App & Crypto"]
    VAL["Pydantic v2 Strict + GSM-7 Codec"]
    CR["SHA-256 Commit-Reveal + K_srv"]
    PIN["In-Memory PIN Strip (R-11)"]
  end
  subgraph L4["Layer 4: Data & Audit"]
    KMS["AES-256 KMS CMK (At Rest)"]
    PG["Isolated Subnets + Row Locks"]
    CHAIN["SHA-256 Hash Chain -> S3 WORM"]
  end
  L1 --> L2 --> L3 --> L4
```

---

## 2. Authentication & Authorisation (RBAC + District ABAC)

| Actor / Persona | Credential Mechanism | Token TTL / Rotation | District Scope (`ABAC`) | Permitted Endpoints |
|---|---|---|---|---|
| **Bystander (`P-01`)** | None (zero-account 2G SMS/IVR) | N/A (single-incident PIN `849217`) | Incident origin only | Indirect via Exotel/DLT GW → `API-01`, `API-02` |
| **Exotel / DLT Gateway** | **mTLS client cert** + `X-DLT-HMAC-SHA256` + IP allowlist | Cert 1 yr; HMAC 90 d | Multi-district | `API-01`, `API-02` |
| **`Rakshak` / EMT PWA (`P-03`)** | Device-bound OTP → RS256 JWT (`aud=field-pwa`) | Access `15 min`, refresh `7 d` | Assigned district/unit | `API-01`, `API-03`, `API-06`, `API-07`, `API-11` |
| **`Arogya Mitra` PMAM (`P-04`)** | Hospital HFR-scoped SSO/OIDC + OTP MFA (SMS HMAC fallback) | Access `15 min`, refresh `8 h` shift | **Own `hospital_id` only** | `API-04`, `API-05`, `API-06`, `API-09` (own cases) |
| **ER Physician (`P-05`)** | Read-only hospital SSO (`ER_VIEWER`) | Access `30 min` | **Own `hospital_id` only** | Read pre-arrival non-diag summary (`API-09` masked) |
| **Police SI (`P-06`)** | **State SSO / OIDC** (NIC/CCTNS) + MFA | Access `15 min` | **Own `ps_code` / district** | `API-08`, `API-09`, `API-10` |
| **NHM / SHAS Auditor** | OIDC + hardware MFA (read-only) | Access `15 min` | Assigned state/district | `API-10`, `API-11`, `CT:DOWN`/turn-away audit views |
| **Platform Admin / SRE** | AWS IAM Identity Center + SSM (no SSH) | Temporary STS `1 h` | Break-glass logged | Ops only — **cannot decrypt `K_srv` or edit `audit_events`** |

- **MVP (Hackathon):** Synthetic demo JWT tokens issued locally for roles in `E-09` (`users_roles`); HMAC/mTLS verifier implemented and unit-tested with fixture certs.
- **v1 (Production):** All privileged human roles enforce **MFA** + `users_roles.active = false` instant kill-switch + `jti` denylist.

---

## 3. Cryptography, Encryption & Key Management

| Control | Standard / Algorithm | MVP (Hackathon) | v1 (Production `ap-south-1`) | Rotation |
|---|---|---|---|---|
| **In Transit** | **TLS 1.3** (min TLS 1.2) + HSTS | Localhost HTTP / optional mkcert | ACM TLS 1.3 at ALB/CloudFront; mTLS to carrier | Automated ACM 1 yr |
| **At Rest (DB, Backups, S3)** | **AES-256-GCM** | Local disk encryption (OS) | **AWS KMS CMK** (`alias/rahat-setu-prod`) | Automatic annual KMS key rotation |
| **Commit-Reveal (`Mode A` 2G)** | `SHA-256(K_srv \|\| MSISDN \|\| geo \|\| ts \|\| PIN_6)` | Public test vector (no `K_srv`!) documented; `K_srv` env supported | **256-bit `K_srv` pepper** in Secrets Manager | Versioned (`v1`→`v2`) every 90 d or on leak |
| **Commit-Reveal (`Mode B` App)** | `SHA-256(MSISDN \|\| geo \|\| ts \|\| salt_64b)` | Real CSPRNG 64-byte salt (`secrets.token_bytes`) | Same (`SubtleCrypto` on device) | Per-incident ephemeral |
| **Velocity Cap (`5/yr Rah-Veer`)** | `HMAC-SHA256(K_vel, E164_MSISDN)` | Ephemeral env key `K_vel` | KMS-wrapped `K_vel` in Secrets Manager | Annual (dual-write overlap) |
| **Audit Chain (`E-04`, `F-14`)** | `SHA-256(prev_hash \|\| canonical_json)` | SQLite/PG chain + verifier | Hourly root-hash anchored to **S3 Object Lock (`COMPLIANCE`)** | Append-only immutable |
| **JWT Signing** | **RS256** (2048-bit RSA) or **EdDSA** | HS256/RS256 local dev key | RS256 private key in Secrets Manager + JWKS | 90 d overlap (`kid`) |
| **Constant-Time Compare** | `hmac.compare_digest` | Mandatory in `commit_reveal.py` | Same | Prevents timing attacks |

> **Raw-PIN In-Memory Rule (`R-11`):** In `Mode A`, `services/codec` parses `2G-TXT` (`38 B`), computes salted `H` in memory, zeroes the local buffer reference, and **never** writes the raw 6-digit PIN to `E-01`, `E-04`, `E-08`, or logs. Reveal (`API-06`) defaults to **TLS desk UI**, with `RV-SMS` (`32 B`) retained strictly as last-resort fallback.

---

## 4. Secrets Management

- **Zero hardcoded credentials:** Enforced by **Gitleaks** on full Git history in [`security.yml`](../../.github/workflows/security.yml).
- **Local dev:** `.env` (gitignored); only `.env.example` with blank placeholders is committed.
- **Production:** **AWS Secrets Manager** (`ap-south-1`), injected into ECS task memory at boot via IAM task-execution role (`Least Privilege`). Secrets are never baked into Docker images or printed in `/v2/health`.

---

## 5. OWASP Top 10:2025 Mitigations

| # | Category (OWASP 2025) | Relevance to RAHAT-SETU | Concrete Mitigation |
|---|---|---|---|
| **A01:2025** | **Broken Access Control** *(incl. SSRF)* | Cross-hospital data peek; SI authenticating another PS's case; webhook SSRF | Strict RBAC + district/hospital/`ps_code` ABAC on every query; outbound egress allowlist (Exotel/Bhashini only, no arbitrary URL fetch) |
| **A02:2025** | **Security Misconfiguration** | Exposed `/docs`, default SQLite debug, permissive CORS | `RAHAT_ENV=prod` disables OpenAPI Swagger if unauthenticated; strict CORS origin allowlist; SecurityHeaders (`CSP`, `X-Content-Type-Options`, `X-Frame-Options: DENY`) |
| **A03:2025** | **Software Supply Chain Failures** | Compromised PyPI/npm dep or GitHub Action | `pip-audit`, `npm audit --audit-level=high`, `Trivy`, **CycloneDX SBOM** on every CI run, lockfiles committed, SHA-pin actions in v1 |
| **A04:2025** | **Cryptographic Failures** | Offline brute force of 6-digit PIN; weak token RNG | Server pepper `K_srv` + `reveal_tries ≤ 5` → `LOCKED`; `secrets` CSPRNG; TLS 1.3; KMS AES-256 |
| **A05:2025** | **Injection** | SQLi in `hospital_id`/`DIGIPIN`; SMS parser injection | Parameterized SQLAlchemy/psycopg queries; strict regex GSM-7 ASCII allowlist (`[A-Z0-9\|:,.\- ]+`, `<160 B`); zero `eval`/`shell=True` |
| **A06:2025** | **Insecure Design** | Bearer-SMS hijack; single-party fake `Rah-Veer` claim | Dual-mode Commit-Reveal (`H[0:24]` pre-arrival), 3-party quorum + `5/yr` cap, non-MDSW logistics guardrail |
| **A07:2025** | **Authentication Failures** | Replay on `API-04`/`API-06`; stolen PMAM credentials | Short TTL JWT + MFA + `Idempotency-Key` + nonce/timestamp window (`±5 min`) on carrier HMAC webhooks |
| **A08:2025** | **Software or Data Integrity Failures** | Tampered audit trail; poisoned hospital seed | Hash-chained `audit_events` (`F-14`) anchored to S3 Object Lock; signed container images (Cosign, v1); checksummed `data/seed/` |
| **A09:2025** | **Security Logging & Alerting Failures** | Missing tamper alert or raw-PIN leaking into logs | Structured JSON logs with redaction denylist, `pii-log-guard` CI gate, `AuditChainBroken` SEV-1 pager, 180d India logs (`CERT-In`) |
| **A10:2025** | **Mishandling of Exceptional Conditions** | Silent routing crash if OSRM/Bhashini dies; unsafe fail-open | Explicit fallbacks: OSRM → Haversine matrix; Bhashini → 4-tap icons; DB lock error → `409 Conflict` (never silently grant reveal!); structured JSON error envelopes |

---

## 6. OWASP Top 10 for LLM Applications (2025) — Optional `M-02` / `M-03` Scope

> **Context:** Core MVP (`M-01` `ETDC` router) is **100% deterministic math — zero LLM**. This table covers the optional online-only `M-02` (`Bhashini IndicConformer` Odia ASR) and `M-03` (indicative rule-based MIST text normalizer), plus any future LLM upgrade!

| ID | Risk | Applies? | Mitigation |
|---|---|---|---|
| **LLM01:2025** | Prompt Injection | Low (`M-02` is ASR, `M-03` is regex) | No generative LLM in critical path; if v2 adds LLM summary, isolate untrusted transcript in strict JSON schema validator |
| **LLM02:2025** | Sensitive Info Disclosure | Yes (`M-02` audio) | Discard audio/raw transcript immediately after extracting `{M,H,B,U}`; zero training retention |
| **LLM03:2025** | Supply Chain | Yes (`M-02` API) | Official govt Bhashini Dhruva endpoint only; TLS pinning; SBOM covers client SDK |
| **LLM04:2025** | Data & Model Poisoning | Low | Read-only vendor ASR inference; zero live fine-tuning on unverified user input |
| **LLM05:2025** | Improper Output Handling | Yes (`M-03` output) | Strict enum whitelist (`M0..M3`, `H0..H1`, `B0..B1`, `U0..U1`) — invalid output discarded → 4-tap icons |
| **LLM06:2025** | Excessive Agency | **Blocked by design** | Neither `M-02` nor `M-03` can dispatch, alter `ETDC` hard gates, authenticate `eDAR`, or unlock `Rah-Veer` |
| **LLM07:2025** | System Prompt Leakage | N/A (no LLM prompt) | Kept documented for any future `v2` assistant |
| **LLM08:2025** | Vector / Embedding Weaknesses | N/A (no RAG/vector DB) | Deterministic Postgres/PostGIS queries only |
| **LLM09:2025** | Misinformation / Hallucination | Yes (noisy Odia WER `15–45%`) | Human confirmation step always required before submit; mandatory `4-tap icon (<6s)` fallback |
| **LLM10:2025** | Unbounded Consumption | Yes (`M-02` API abuse) | `max_audio_sec = 30`, per-session rate limit, auto-fallback circuit breaker (`FF_BHASHINI_ASR=false`) |

---

## 7. Secure SDLC, Scanning & Penetration-Test Plan

- **Pre-Commit / PR:** `ruff`, `mypy`, `bandit`, `gitleaks`, `pip-audit`, `npm audit`, `CodeQL (python + js/ts)`, `Trivy` + **CycloneDX SBOM**, `pii-log-guard`, `mdsw-copy-guard` (all automated in `.github/workflows/`).
- **Pre-Pilot VAPT (`₹25,000` budgeted):** Black-box + grey-box API & PWA pen-test covering `API-01..API-12`, Commit-Reveal race conditions, JWT/RBAC IDOR, SMS replay, and WAF bypass prior to Sundargarh live traffic.
- **State Scale Audit (`₹3,00,000` STQC budgeted):** Full **CERT-In empaneled auditor / STQC** Web/API Security Audit Certificate (mandatory before NIC MeghRaj / Odisha Govt portal go-live!), repeated annually or upon major architecture change (`RS3`).
- **Vulnerability Disclosure:** Security contact & SLA documented in root `SECURITY.md` (`ack ≤ 24h`, `CRITICAL` patch `≤ 72h`).
