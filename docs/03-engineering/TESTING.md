# TESTING — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi (All — Rishabh: Crypto/API, Suraj: Routing/DIGIPIN/Sim, Anuj: UI/E2E)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [BACKEND](BACKEND.md) · [FRONTEND](FRONTEND.md) · [AI_EVALS](../04-ai/AI_EVALS.md) · [SECURITY_ARCHITECTURE](../06-security-compliance/SECURITY_ARCHITECTURE.md)

---

## 1. Test Pyramid & Tools

```mermaid
flowchart TB
    E2E["E2E Playwright (~5 specs)
2:00 Demo Flow, Offline Race, Tamper Drawer"]
    INT["Integration & Contract (~30 specs)
FastAPI TestClient + SQLite/PG + OpenAPI 3.1"]
    SEC["Security & Crypto Tamper (~20 specs)
Hijack, Replay, 6th-PIN Lock, Log Redaction"]
    UNIT["Unit Tests (~120+ specs, <2s)
pytest (codec, DIGIPIN, ETDC, M-03) + Vitest (PWA/UI)"]
    E2E --> INT --> SEC --> UNIT
```

| Layer | Tooling | Location | Target Speed | Coverage Target |
|---|---|---|---:|---:|
| **Unit (Python)** | `pytest` + `pytest-cov` + `hypothesis` (fuzz codec) | `tests/unit/` | `<3 s` | **≥95%** on `services/codec/` & `services/routing/` |
| **Unit (TS/React)** | `Vitest` + `@testing-library/react` | `apps/*/src/**/*.test.ts(x)` | `<5 s` | ≥80% on `codec/`, `hooks/`, `EtdcBreakdownCard` |
| **Integration / Contract** | `pytest` + `httpx.AsyncClient` + `schemathesis` (`openapi.yaml`) | `tests/integration/` | `<15 s` | ≥85% across `API-01..API-12` |
| **Security / Crypto Tamper** | `pytest` + `pip-audit` + Ruff `S` | `tests/security/` | `<10 s` | **100%** of threat-matrix rows (`R-03`, `R-04`, `R-08`, `R-11`) |
| **E2E & Visual Smoke** | `Playwright` (Chromium desktop + mobile `360×640` throttled) | `tests/e2e/` | `<60 s` | Full 2:00 demo video path offline (`Rule 03`) |
| **Simulation / Rule 02** | `services/sim/sim_benchmark.py` (fixed RNG seeds) | `tests/unit/test_sim_repro.py` | `<20 s` | Identical JSON digest across repeat runs |

> **Zero Real PII Rule:** Every test uses **synthetic test data only** (`MSISDN = "9876543210"`, fake PIN `849217`, fake victim UUIDs, zero real patient names, zero real Aadhaar/ABHA numbers).

---

## 2. Mandatory Unit Test Specifications (Exact Vectors)

### 2.1 `DIGIPIN` India Post Spec v1 (`tests/unit/test_digipin.py` — `F-02`)
Bit-for-bit verification against official `INDIAPOST-gov/digipin` reference coordinates:

| Test Case | Lat, Lon | Expected Display (`12 ch`) | Expected Storage (`CHAR(10)`) | Assertion |
|---|---|---|---|---|
| **Dak Bhawan (Official Vector)** | `28.622788, 77.213033` | **`39J-49L-L8T4`** | `39J49LL8T4` | Exact encode + decode round-trip error `≤ 4 m` |
| **Lahunipara (NH-143 Pilot)** | `21.8832, 84.9381` | **`2M2-KC6-K2TM`** | `2M2KC6K2TM` | Exact match + round-trip `≤ 4 m` |
| **Rajamunda (NH-143 Pilot)** | Verified pilot centroid | **`2M2-K39-JPPP`** | `2M2K39JPPP` | Exact encode + decode round-trip |
| **Out-of-Bounds Reject** | `51.5074, -0.1278` (London) | Raises `ValueError` | — | Fails closed outside India bounding box |
| **Format Normalization** | `"2m2-kc6-k2tm"` | `2M2-KC6-K2TM` | `2M2KC6K2TM` | Lowercase/hyphenated input normalized cleanly |

### 2.2 GSM-7 SMS Codec & Byte/Septet Budget (`tests/unit/test_sms_codec.py` — `F-01`)
Tests both **ASCII byte count** AND **GSM 03.38 7-bit septet count** (where `|` requires escape `0x1B 0x40` = **2 septets**!):

| Frame | Exact Reference Payload | ASCII Bytes | GSM-7 Septets | Hard Cap |
|---|---|---:|---:|---:|
| **`CR`** | `RS2\|CR\|396cfedb44971d30c330a335\|21.8832,84.9381\|2M2KC6K2TM\|M2\|H0\|B1\|U1\|T6b2ab5f0` | **`80 B`** | **`89`** | `≤ 160` |
| **`2G-TXT`** | `RS2 21.8832 84.9381 M2 H0 B1 U1 849217` | **`38 B`** | **`38`** | `≤ 160` |
| **`RV-SMS`** | `RS2\|RV\|OD-SNG-26-08841\|849217\|OK` | **`32 B`** | **`36`** | `≤ 160` |
| **`AK`** | `RS2\|AK\|OD-SNG-26-08841\|JPRKL01\|CT:Y\|IC:4\|OT:Y\|GJ:Y\|PK:Y\|T6b2ab64a` | **`65 B`** | **`74`** | `≤ 160` |
| **`SL`** | `RS2\|SL\|OD-SNG-26-08841\|PS:LAHN\|LV:RED\|REM:06H\|EDAR:PEND\|AUTH:1` | **`62 B`** | **`69`** | `≤ 160` |

Additional assertions:
- Timestamp round-trip: `0x6b2ab5f0` == `1797961200` (`2026-12-22T23:10:00+05:30`) and `0x6b2ab64a - 0x6b2ab5f0 == 90s`.
- Non-ASCII / Odia / emoji injection inside an ASCII frame raises `ValueError("GSM-7 violation")` (prevents accidental UCS-2 70-char multi-part SMS wallet drain `R-08`).
- `2G-TXT` parser strips raw `849217` from returned sanitized DTO (`assert "849217" not in repr(parsed_event)`).

```python
# tests/unit/test_sms_codec.py (excerpt)
def gsm7_septets(text: str) -> int:
    ext = set("^{}\\[~]|€\f")
    return sum(2 if ch in ext else 1 for ch in text)

def test_exact_frame_budgets():
    cr = "RS2|CR|396cfedb44971d30c330a335|21.8832,84.9381|2M2KC6K2TM|M2|H0|B1|U1|T6b2ab5f0"
    assert len(cr.encode("ascii")) == 80
    assert gsm7_septets(cr) == 89
    assert gsm7_septets(cr) <= 160
```

### 2.3 `ETDC` Capability-Gated Router & Skip-CHC Guardrail (`tests/unit/test_etdc_router.py` — `F-05`, `M-01`)
Tests the NH-143 Lahunipara worked scenario (`ILLUSTRATIVE` queue/admin values matching blueprint):

| Scenario | CHC Lahunipara (`no CT`) | RGH / Hi-Tech Campus (`un-ACKed`) | JP Hospital (`ACK + CT`) | Expected Winner & Delta |
|---|---:|---:|---:|---|
| **Default** (`RGH Q=38m`) | `6+10+115+15 = 146m` (`SKIP: NO_CT_TRANSFER_BAN`) | `70+38+0+18 = 126m` (`BACKUP_2`) | `75+6+0+0 = 81m` (`WINNER`) | JP wins **`-65m` vs CHC**, **`-45m` vs RGH** |
| **Moderate RGH Q** (`18m`) | `146m` (`SKIP`) | `70+18+0+18 = 106m` | `81m` | JP wins **`-25m` vs RGH** |
| **Zero RGH Q** (`0m`) | `146m` (`SKIP`) | `70+0+0+18 = 88m` | `81m` | JP wins **`-7m` vs RGH** |
| **Minor `AMBER` Crash** (`U0, B0, M1`) | `6+10+0+15 = 31m` (gate NOT triggered) | `126m` | `81m` | CHC eligible (transfer ban gate only fires on `(U1 \| B1 \| M2+H0)`) |
| **Stale Pulse (`>4h`)** on JP | `146m` | `126m` | `81m + stale_penalty` | Adds `require_voice_confirm=True` flag (`R-01`) |
| **JP `CT:DOWN` Decline (`F-10`)** | `146m` | `126m` | `EXCLUDED` + audit row | Automatic reroute to RGH Backup #2 (`R-03`/`R-07`) |

---

## 3. Crypto Tamper & Security Suite (`tests/security/` — `F-04`, `F-14`, `R-04`, `R-11`)

| Test File & Case | Attack Simulated | Expected Result |
|---|---|---|
| `test_commit_reveal.py::test_public_vector_no_pepper` | Recompute `SHA-256("9876543210\|21.8832,84.9381\|1797961200\|849217")` | Equals `396cfedb44971d30c330a3350e23ca85d34cf09450f4d56353d7bd3efaeea92c` (`p24 = 396cfedb44971d30c330a335`) |
| `test_commit_reveal.py::test_pepper_changes_digest` | Compare Mode A w/ `K_srv_1` vs `K_srv_2` vs empty | All three digests differ (offline 6-digit PIN brute-force blocked!) |
| `test_commit_reveal.py::test_bearer_hijack_rejected` | Attacker copies `p24` hash or swaps helper `MSISDN` at reveal | HTTP `403` / `ValueError`; `reveal_state` stays `COMMITTED`, `reveal_tries += 1` |
| `test_commit_reveal.py::test_replay_double_claim_blocked` | Valid reveal submitted twice sequentially & concurrently (10 threads) | Exactly **1** HTTP `200`, **9** HTTP `409`; `rahveer_claims` count == `1` |
| `test_commit_reveal.py::test_sixth_pin_locks_incident` | 5 wrong PINs followed by the **correct** PIN on attempt #6 | Attempt 5 sets `reveal_state = 'LOCKED'`; attempt 6 returns HTTP `423` (locked) |
| `test_commit_reveal.py::test_five_per_year_cap` | Same `msisdn_hmac` reveals 6 distinct crashes in 2026 | 6th claim flagged `CAP_EXCEEDED_REVIEW` (manual DEC review, no auto PFMS payout) |
| `test_audit_chain.py::test_mid_chain_tamper_detected` | Mutate `payload_hash` or `actor_role` of event #3 directly in SQLite | `GET /v2/audit/{id}/timeline` returns `chain_valid: false`, `broken_at_seq: 3` |
| `test_log_redaction.py::test_no_pin_or_msisdn_in_logs` | Run full commit → `2G-TXT` → reveal cycle with `caplog` | Zero occurrences of `"849217"` or `"9876543210"` across logs & audit JSON |
| `test_rbac.py::test_cross_hospital_ack_forbidden` | `PMAM` token for `CHCLH01` POSTs ACK to `/v2/hospitals/JPRKL01/ack` | HTTP `403 Forbidden` |
| `test_sms_ratelimit.py::test_wallet_drain_throttled` | Burst 25 SMS frames from same source within 60s | First allowed within bucket; excess rejected with HTTP `429` (`R-08`) |

---

## 4. Contract, Integration & Load Tests

- **OpenAPI 3.1 Contract (`tests/integration/test_openapi_contract.py`):** Loads `api/openapi.yaml`, asserts every `API-01..API-12` path exists in FastAPI `app.routes`, and validates sample payloads with `schemathesis` or `jsonschema`.
- **FHIR R4 / eDAR / TMS 2.0 Export (`API-09`):** Asserts `resourceType == "Bundle"`, `type == "document"`, presence of `Composition`, `Patient` (Temp-UUID, zero raw `commit_hash` preimage!), `Location` (`DIGIPIN`), `Organization`, `Observation` (non-diagnostic logistics note), and `Task` (`48h`/`24h` SLA status).
- **ACK Cascade Timer (`F-06`):** Fast-forward clock injection test verifies `OFFERED → SMS_FALLBACK (90s) → EXPIRED (270s cumulative) → Backup #2 OFFERED`.
- **SLA Nudge (`F-09`):** Verify `T-6h` generates exactly **one** `SL` (`62 B`) message row in `sms_deliveries` and never double-sends on subsequent ticks.
- **Load Smoke (documented in [PERFORMANCE](PERFORMANCE.md)):** `k6` script simulating 100 concurrent active crashes (statewide surge proxy) checks p95 latency SLOs.

---

## 5. Vitest (Frontend Unit) & Playwright (2:00 Demo E2E Script)

### 5.1 Vitest Plan (`apps/field-pwa/` & `apps/web/`)
- `smsFrame.test.ts`: Parity check against Python byte vectors (`80 / 38 / 32 / 65 / 62 B`).
- `FourIconTriage.test.tsx`: All 4 icons render Odia (`lang="or"`) + English labels, `≥ 64×64px` classes, keyboard-reachable, produce exact `M2 H0 B1 U1` string in `< 1s`.
- `EtdcBreakdownCard.test.tsx`: Renders `SIMULATED_SEED` badge and `SKIP CHC Lahunipara` transfer-ban message with zero diagnostic language (`R-05`).
- `useCountdown.test.ts`: Accurate IST `48:00:00 → 06:00:00` transition triggering `T-6h` amber/red styling.

### 5.2 Playwright E2E Demo Script (`tests/e2e/demo_flow.spec.ts`)
Mirrors the exact **2:00 Demo Video** (`20s/70s/30s`) while intercepting/blocking all external internet origins (`Rule 03` offline proof!):

```ts
import { test, expect } from "@playwright/test";

test("offline 2-minute demo clickthrough (NH-143 Lahunipara -> JP Hospital)", async ({ page, context }) => {
  // Block external internet calls to prove Rule 03 offline reproducibility
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (["localhost", "127.0.0.1"].includes(url.hostname)) return route.continue();
    return route.abort();
  });

  // 1. Field PWA: 4-tap trigger -> 2M2-KC6-K2TM + 38B SMS / 80B CR preview
  await page.goto("http://localhost:5174/");
  await page.getByRole("button", { name: /2W.*Head/i }).click();
  await page.getByRole("button", { name: /Bleed/i }).click();
  await page.getByRole("button", { name: /Unconscious/i }).click();
  await expect(page.getByText("2M2-KC6-K2TM")).toBeVisible();
  await expect(page.getByText(/80 B/)).toBeVisible();

  // 2. Dispatch Race: Blind CHC (146m) vs RAHAT-SETU JP Hospital (81m)
  await page.goto("http://localhost:5173/dispatch?inc=OD-SNG-26-08841");
  await expect(page.getByText(/CHC Lahunipara/i)).toBeVisible();
  await expect(page.getByText(/146\s*m/)).toBeVisible();
  await expect(page.getByText(/JP Hospital/i)).toBeVisible();
  await expect(page.getByText(/81\s*m/)).toBeVisible();

  // 3. Arogya Mitra 1-Tap ACK -> FHIR R4 / eDAR / TMS 2.0 JSON preview
  await page.goto("http://localhost:5173/pmam?inc=OD-SNG-26-08841");
  await page.getByRole("button", { name: /^ACCEPT$/i }).click();
  await expect(page.getByText(/ACCEPTED/i)).toBeVisible();
  await page.getByRole("button", { name: /FHIR R4/i }).click();
  await expect(page.getByText('"resourceType": "Bundle"')).toBeVisible();

  // 4. Police SI 48h SLA Clock + Tamper Attack Demo Drawer
  await page.goto("http://localhost:5173/police?inc=OD-SNG-26-08841");
  await expect(page.getByText(/48:00|47:59/)).toBeVisible();
  await page.getByRole("button", { name: /Attack Demo/i }).click();
  await page.getByRole("button", { name: /Replay Copied Hash/i }).click();
  await expect(page.getByText(/REJECTED/i)).toBeVisible();
  await page.getByRole("button", { name: /Reveal With Valid PIN/i }).click();
  await expect(page.getByText(/VERIFIED/i)).toBeVisible();
});
```

---

## 6. CI Quality Gates (Summary — Full YAML in [CICD](../05-ops/CICD.md))

| Gate | Command | Blocks Merge? |
|---|---|---|
| Python lint & security | `ruff check . && mypy services/codec services/routing` | **Yes** |
| Dependency audit | `pip-audit` | **Yes** (High/Critical) |
| Unit + Integration + Security | `pytest --cov=services --cov-fail-under=85` | **Yes** |
| Frontend type/lint/unit | `npm run typecheck && npm run lint && npm test` | **Yes** |
| `field-pwa` `<50 KB` budget | `npm run build --workspace=apps/field-pwa && node scripts/check_pwa_size.mjs` | **Yes** |
| E2E offline demo | `npx playwright test` | **Yes** on PR to `main` |
| Non-MDSW forbidden terms grep | `python scripts/check_mdsw_terms.py` | **Yes** |

---

## 7. Manual Demo-Day Verification Script (Pre-Recording Checklist)

1. Disconnect Wi-Fi (or toggle DevTools Offline on browser) after local servers start.
2. Verify `GET http://localhost:8000/v2/health` shows `mdsw_boundary: "logistics_only"`.
3. Click through Field PWA (`<6s` stopwatch) → confirm Odia glyph rendering (`Nirmala UI` / `Noto Sans Oriya`, zero tofu boxes `□□□`).
4. Confirm Dispatch Race clearly reads **`SIMULATED_SEED`** pill on illustrative queue/bed numbers (`Rule 02`).
5. Trigger `Attack Demo`: copied hash **REJECTED**, 6th wrong PIN **LOCKED**, fresh valid PIN **VERIFIED**.
6. Trigger `SI Authenticate` → confirm hash-chain badge reads **`CHAIN_VALID`** (`API-10`).
7. Confirm Monte Carlo PNG charts match the exact `git rev-parse --short HEAD` commit before recording the 2:00 video.
