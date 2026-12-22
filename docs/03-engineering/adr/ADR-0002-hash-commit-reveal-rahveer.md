# ADR-0002 — Dual-Mode `SHA-256` Commit-Reveal for Anti-Hijack `Rah-Veer` Receipts
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [ARCHITECTURE](../ARCHITECTURE.md) · [DATA_MODEL](../DATA_MODEL.md) · [API_SPEC](../API_SPEC.md) · [PROJECT_BRIEF](../../00-overview/PROJECT_BRIEF.md)

---

- **ADR ID:** `ADR-0002`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe
- **Related IDs:** `F-04`, `E-01`, `E-04`, `E-05`, `API-01`, `API-02`, `API-06`, `R-04`, `R-11`

## 1. Context & Problem Statement
India's `Rah-Veer` scheme (21 Apr 2025) awards **`₹25,000`** to Good Samaritans (capped at **`5` awards/year**), yet **MV Act s.134A** protects bystanders from disclosing identity or appearing at police stations at the crash scene. Naive implementations send a plain bearer token, QR code, or raw phone number over SMS/dispatch screens — allowing anyone who intercepts an SMS, snaps a dispatch monitor, or forwards a receipt to **hijack the `₹25,000` claim**.

## 2. Decision Drivers
- Keep **zero plaintext MSISDN** and **zero raw PIN** in `incidents`, dispatch alerts, ER screens, or `FHIR R4` exports.
- Prevent **offline brute force** of 6-digit human-memorable 2G PINs (`10^6` space is trivial on a GPU without a secret pepper).
- Enforce **single-use atomic reveal** and the **`5/yr` statutory cap** without breaking bystander anonymity pre-arrival.

## 3. Considered Options
1. **Plain bearer token / QR receipt** — forwarded SMS steals reward.
2. **Unsalted / unpeppered `SHA-256(MSISDN || geo || ts || PIN_6)`** — safe against forwarding, but an attacker with the hash + approximate GPS/time brute-forces `PIN_6` offline in milliseconds.
3. **Dual-Mode Commit-Reveal:**
   - **Mode A (2G/IVR):** `H = SHA-256(K_srv || MSISDN || geo || ts || PIN_6)` where server pepper `K_srv` never leaves the gateway/KMS.
   - **Mode B (`Rakshak` App):** `H = SHA-256(MSISDN || geo || ts || salt_64b)` with 64-byte cryptographic salt from WebCrypto.
   - Velocity cap via `msisdn_hmac = HMAC-SHA256(K_vel, MSISDN)` (separate secret key `K_vel`).

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| Bearer token / QR | Trivial UX | Insider/SMS hijack steals `₹25k` |
| Unpeppered `SHA-256` | Verifiable publicly | Offline brute-force breaks 6-digit PIN |
| **Dual-Mode Commit-Reveal (Chosen)** | Stops forwarding, replay (`UNIQUE(commit_hash)`), offline crack (`K_srv`), and double-claim (`reveal_tries ≤ 5` → `LOCKED`) | Requires KMS key hygiene + TLS desk primary for reveal (`R-11`) |

## 5. Decision Outcome
**Chosen option:** **Option 3 — Dual-Mode `SHA-256` Commit-Reveal (`F-04`).**

Pre-arrival `CR` frames carry only the 24-hex prefix `H[0:24]` (e.g., public unpeppered doc vector `396cfedb44971d30c330a335`). Gateway computes full peppered `H` and strips raw `PIN_6` in memory (`R-11`). At hospital arrival, **TLS desk primary** (`API-06`) performs an atomic transaction (`SELECT ... FOR UPDATE` on PG / `BEGIN IMMEDIATE` on SQLite) verifying constant-time `hmac.compare_digest` with `reveal_tries < 5`. `commit_hash` and `msisdn_hmac` are excluded from `FHIR R4` exports (`DPDP`).

### Consequences
- **Positive:** Protects Good Samaritan anonymity until voluntary claim; stops insider claim theft and replay attacks; enforces `5/yr` cap cleanly.
- **Negative / Residual Risk:** Does **not** prevent a **collusive staged fake crash** (`R-04`) — mitigated by mandatory **3-party quorum** (helper + ER intake + police `eDAR`) and District Level Appraisal / DEC review. SMSC carrier logs remain a risk if SMS reveal is used, so `RV-SMS` omits MSISDN and TLS desk entry is primary (`R-11`).
- **MVP vs v1:** MVP runs real crypto with `.env` test keys + public unpeppered test vector for reproducible judging; v1 stores `K_srv`/`K_vel` in AWS KMS/Secrets Manager (`ap-south-1`) with 90d rotation.

## 6. Verification / Exit Test
- Tamper test suite verifies: (a) copied `H[0:24]` fails reveal, (b) replay returns `409 ERR_ALREADY_REVEALED`, (c) 5 bad PINs return `423 ERR_REVEAL_LOCKED`, (d) 6th claim in 12 months returns `CAP_EXCEEDED`, (e) public vector matches `396cfedb44971d30c330a3350e23ca85d34cf09450f4d56353d7bd3efaeea92c`.
