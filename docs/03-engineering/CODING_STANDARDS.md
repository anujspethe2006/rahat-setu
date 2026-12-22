# CODING_STANDARDS — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi (All Engineers)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [FRONTEND](FRONTEND.md) · [BACKEND](BACKEND.md) · [GIT_WORKFLOW](GIT_WORKFLOW.md) · [TESTING](TESTING.md) · [CICD](../05-ops/CICD.md)

---

## 1. Core Engineering Principles

1. **Life-Safety Clarity > Cleverness:** Prefer explicit pure functions (`etdc_router.py`, `sms_codec.py`) over metaprogramming or implicit magic. A tired NHM reviewer must read `ETDC` logic in 60 seconds.
2. **Non-MDSW Vocabulary Discipline (`R-05`):** Never write medical-diagnostic claims in code identifiers, comments, docstrings, API responses, or UI text.
   - **Approved:** `triage_flags`, `logistics_tier`, `non_diagnostic_notice`, `requires_ct_24x7`, `avpu_unresponsive_flag`
   - **Forbidden:** `diagnose_tbi()`, `bleed_probability`, `clinical_risk_score`, `medical_recommendation`, `prescribed_hospital`
3. **Zero Silent Fallbacks on Crypto / Auth / SMS Length:** Fail closed (`raise ValueError` / HTTP `4xx`). Only external *availability* dependencies (`OSRM`, `Bhashini`) may degrade gracefully — and must emit an explicit `fallback_used` flag.
4. **Honest Data Provenance:** Every seeded facility record carries `source_tag` (`OSM_VERIFIED`, `GOV_REGISTRY`, `SIMULATED_SEED`). Never strip provenance tags when serializing API responses or exporting charts.

---

## 2. Python Style Guide & Tooling (`services/`, `ai/`, `scripts/`, `tests/`)

- **Target:** Python `3.11+` (`3.12` recommended), UTF-8 everywhere (`open(..., encoding="utf-8")` mandatory for Windows compatibility with Odia text!).
- **Formatter & Linter:** **Ruff** (replaces Black, isort, Flake8).
- **Type Checker:** **mypy** (`strict = true` on `services/codec/` and `services/routing/`).
- **Security Scanner:** **pip-audit** + Ruff `S` (`bandit`) rules.

### Concrete `pyproject.toml` Snippet
```toml
[project]
name = "rahat-setu"
version = "0.1.0"
requires-python = ">=3.11"

[tool.ruff]
target-version = "py312"
line-length = 100
src = ["services", "ai", "scripts", "tests"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "S", "N", "DTZ", "ASYNC", "RUF"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "S105", "S106"] # Synthetic test asserts/PINs/tokens only

[tool.mypy]
python_version = "3.12"
strict = true
warn_unused_ignores = true
disallow_untyped_defs = true
plugins = ["pydantic.mypy"]
```
*Note: In production `services/**`, `S101` (`assert`) must NOT be ignored; rely on explicit `if ...: raise ValueError(...)` so `python -O` never strips checks.*

### Python Rules
- Always use **timezone-aware UTC datetimes** (`datetime.now(timezone.utc)`) internally; convert to `IST (UTC+05:30)` only at display/log formatting (`DTZ` rule enforced).
- Never use `hashlib.md5` or `sha1`; use `hashlib.sha256` and `hmac.compare_digest` for all secret/commit comparisons.
- Never format SQL with f-strings; always use SQLAlchemy bound parameters.
- All SMS codecs check both **ASCII byte length** (`len(s.encode("ascii"))`) **and GSM-7 septet length** (`|` counts as 2 septets because GSM 03.38 escape `0x1B 0x40`).
- Always pass `encoding="utf-8"` to `Path.read_text` / `Path.write_text` (Windows defaults to `cp1252`, which breaks Odia strings).

---

## 3. TypeScript & React Style Guide (`apps/web/`, `apps/field-pwa/`)

- **Target:** TypeScript `5.x`, React `19.3.1`, Vite `8.4.5`, Tailwind CSS `4.3.5`.
- **Lint & Format:** **ESLint** (flat config `eslint.config.js`) + **Prettier** + `tsc --noEmit`.

### Concrete `tsconfig.json` Compiler Strictness
```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": true,
    "jsx": "react-jsx",
    "isolatedModules": true,
    "skipLibCheck": true
  }
}
```

### Concrete `eslint.config.js` Snippet
```js
import js from "@eslint/js";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";

export default tseslint.config(
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,
  {
    plugins: { "react-hooks": reactHooks },
    rules: {
      ...reactHooks.configs.recommended.rules,
      "@typescript-eslint/no-explicit-any": "error",
      "@typescript-eslint/no-floating-promises": "error",
      "no-console": ["warn", { allow: ["warn", "error"] }],
      "no-restricted-syntax": [
        "error",
        {
          selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']",
          message: "XSS banned: render escaped text nodes or <pre> blocks only."
        }
      ]
    }
  }
);
```

### Frontend Rules
- **Function components only**, props typed with `interface <Name>Props`.
- **`field-pwa` Zero-Bloat Gate:** No third-party state/router/UI icon libraries (`lucide-react` full import prohibited; inline minimal SVGs directly to stay `<50 KB` gzipped).
- **Accessibility:** Every icon-only button requires `aria-label` in the active locale (`en` or `or`).
- **Odia Script Handling:** Wrap Odia copy with `lang="or"` so screen readers and browsers pick `Nirmala UI` / `Noto Sans Oriya` reliably.

---

## 4. Naming Conventions

| Layer | Convention | Example |
|---|---|---|
| Python files / functions / vars | `snake_case` | `etdc_router.py`, `compute_commit_hash()`, `triage_flags` |
| Python classes / Pydantic DTOs | `PascalCase` | `EtdcCandidate`, `CommitRequest`, `ProblemDetails` |
| Constants / Env vars | `UPPER_SNAKE_CASE` | `MAX_REVEAL_TRIES = 5`, `K_SRV`, `PULSE_TTL_HOURS = 4` |
| TS/React components | `PascalCase.tsx` | `DispatchRaceView.tsx`, `EtdcBreakdownCard.tsx` |
| TS hooks / utilities | `camelCase.ts` | `useCountdown.ts`, `smsFrame.ts` |
| DB tables / columns (`E-01..E-10`) | `snake_case` plural / singular | `incidents.commit_hash`, `dispatch_offers.etdc_min` |
| REST API paths (`API-01..API-12`) | `/v2/` + kebab-case nouns | `POST /v2/incidents/{id}/verify-dropoff` |
| SMS frames (`F-01`) | Uppercase tag + `\|` (`2G-TXT` space) | `RS2\|CR\|...`, `RS2\|AK\|...`, `RS2\|SL\|...` |
| DIGIPIN storage vs display | Storage: 10-char raw; UI: `XXX-XXX-XXXX` | DB `2M2KC6K2TM` · UI `2M2-KC6-K2TM` |
| Incident ID | `OD-<DIST3>-<YY>-<SEQ5>` | `OD-SNG-26-08841`, `OD-KHR-26-00104` |
| Hospital ID | `<NAME5><SEQ2>` uppercase | `JPRKL01`, `CHCLH01`, `RGHRK01` |

---

## 5. Logging, Secrets & PII Redaction Rules (`CERT-In` 180d + `DPDP`)

Every log line uses structured JSON (`structlog` in Python).

| Field | Allowed in Logs? | Rule |
|---|---|---|
| `incident_id`, `hospital_id`, `etdc_min`, `skip_reason`, `trace_id` | **YES** | Safe operational telemetry |
| `commit_hash` (`p24` prefix only, e.g. `396cfedb44971d30c330a335`) | **YES** | Safe pre-reveal correlation ref |
| Raw `PIN_6` (`849217`), `salt_64b`, `K_srv`, `K_vel`, JWT tokens | **NEVER** | Hard redaction filter + unit test (`R-11`) |
| Raw bystander/victim `MSISDN` (`9876543210`), Aadhaar, ABHA number | **NEVER** | Log `msisdn_hmac[:12]` only |
| Exact victim home address / raw Bhashini audio bytes | **NEVER** | Ephemeral RAM processing; crash road geo only |
| Odia ASR raw transcript text | **NO (Prod)** | Log hashed transcript ID + extracted `M/H/B/U` flags only |

---

## 6. Error Handling & Comments

- **Never bare `except:` or swallowed exceptions.** Catch specific exceptions (`ValueError`, `httpx.TimeoutException`, `IntegrityError`), log structured context, and emit either RFC 9457 Problem Details or an explicit degraded status.
- **Docstrings:** Google-style on all public functions in `services/codec/` and `services/routing/`. State units explicitly (`_min`, `_m`, `_km`, `_bytes`, `_septets`).
- **Comments explain *why*, not *what*:** e.g., `# Dec 2026 Odisha 108 SOP bars secondary transfer of stable RTA patients; add private transfer penalty.`
- **No dangling `TODO`:** Format as `TODO(owner, YYYY-MM-DD): reason` (e.g., `TODO(rishabh, 2027-01-15): swap SQLite WAL lock for PG FOR UPDATE`).

---

## 7. Code Review Checklist (Before Merging Any PR)

- [ ] No diagnostic/MDSW-triggering wording introduced (`R-05`).
- [ ] No secrets, raw PINs, plaintext MSISDNs, or real PII added (including fixtures/tests).
- [ ] `DIGIPIN` stored unhyphenated (`CHAR(10)`), displayed hyphenated (`XXX-XXX-XXXX`).
- [ ] `SIMULATED_SEED` tags preserved; zero fake live metrics presented as measured.
- [ ] SMS codec changes still pass ASCII byte + GSM-7 septet (`≤160`) tests.
- [ ] Mutating endpoints include `Idempotency-Key` + RBAC/ABAC scope check.
- [ ] `apps/field-pwa` gzipped bundle still **`<50 KB`**.
- [ ] Ruff, mypy, ESLint, `tsc --noEmit`, pytest, and Vitest pass locally / in CI.
- [ ] `api/openapi.yaml` and `apps/web/src/api/types.ts` regenerated if any `API-xx` changed.
