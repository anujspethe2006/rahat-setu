# GIT_WORKFLOW — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi (Rishabh Shah, Lead)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [CONTRIBUTING](../../CONTRIBUTING.md) · [CODING_STANDARDS](CODING_STANDARDS.md) · [CICD](../05-ops/CICD.md)

---

## 1. Branching Strategy (MVP vs v1 Pilot)

| Phase | Model | Why |
|---|---|---|
| **MVP (95.5h Hackathon, 3 devs)** | **Trunk-Based** (`main` + short-lived `<6h` branches) | Zero merge hell across Rishabh (backend/crypto), Suraj (routing/DIGIPIN/sim), and Anuj (PWA/UI) before the **H72 feature freeze (`26 Dec 00:00 IST`)**. |
| **v1 (90-Day Sundargarh/Khordha Pilot)** | **GitHub Flow** with protected `main`, staging auto-deploy, and release tags | Adds mandatory 1-peer review + CODEOWNERS approval for crypto/routing/compliance changes + signed tags for NHM/SHAS auditability. |

```mermaid
flowchart LR
    M0["main (always runnable)"] --> F1["feat/F-05-etdc-router"]
    M0 --> F2["feat/F-06-pmam-desk"]
    F1 --> PR1["PR + CI checks (ruff/pytest/size)"]
    F2 --> PR2["PR + CI checks (eslint/vitest/pwa<50KB)"]
    PR1 --> M1["main (squashed)"]
    PR2 --> M1
    M1 --> T1["tag: v0.1.0-mvp (H72 Freeze)"]
    T1 --> HF["hotfix/video-typo"]
    HF --> T2["tag: v0.1.1-submission"]
```

**Golden Rule:** `main` MUST stay **1-command runnable from a fresh clone** (`Rule 03`) at the end of every work block. Never push broken `main`.

---

## 2. Branch Naming

Format: `<type>/<id-or-scope>-<short-kebab>` (all lowercase, hyphens only, max ~48 chars).

| Type | Purpose | Example |
|---|---|---|
| `feat/` | New feature mapped to `F-xx` / `API-xx` | `feat/F-04-commit-reveal-lockout` |
| `fix/` | Bug fix (include `R-xx` or issue #) | `fix/sms-gsm7-pipe-septet-count` |
| `docs/` | Documentation updates | `docs/03-engineering-testing` |
| `perf/` | Bundle size / latency optimization | `perf/pwa-trim-under-50kb` |
| `test/` | Tests, synthetic fixtures, eval harness | `test/e2e-demo-race-playwright` |
| `chore/` | Tooling, CI, dependency bumps | `chore/ci-pip-audit-workflow` |
| `hotfix/` | Post-freeze urgent fix (branched from tag) | `hotfix/offline-map-geojson-path` |

---

## 3. Commit Convention (Conventional Commits 1.0.0)

Format: `<type>(<scope>): <imperative summary>` (`≤72` chars, lowercase, no trailing period).

**Allowed Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.

**Allowed Scopes (aligned to repo folders):**
`codec` · `routing` · `api` · `sim` · `pwa` · `web` · `ai` · `data` · `infra` · `schemas` · `docs` · `ci`

**Examples:**
```text
feat(codec): add Mode A K_srv peppered SHA-256 commit-reveal (F-04)
feat(routing): enforce Dec 2026 108 transfer-ban CT gate (F-05)
fix(codec): count GSM-7 pipe escape as 2 septets in length validator
test(e2e): add 2-minute demo race and tamper-block Playwright spec
docs(ai): mark Odia ASR WER ranges as baseline pending live run (Rule 02)
chore(ci): fail build when apps/field-pwa gzip exceeds 50 KB
```
Include `Refs: F-04, R-11` or `Closes #42` in the commit body when relevant. Never commit `.env`, `*.sqlite`, `*.db`, real phone numbers, audio files, or `node_modules/`.

---

## 4. Pull Request Rules & Merge Strategy

| Rule | MVP (Hackathon) | v1 (Production Pilot) |
|---|---|---|
| Squash merge to `main` | Yes (clean linear history) | Yes (linear changelog) |
| Required CI checks | `lint` + `unit` + `pwa-size` | `lint` + `unit` + `integration` + `security` + `e2e` + `eval` |
| Human approvals | Self-merge OK **only** for docs/UI tweaks; **1 peer** required for `services/codec/` & `services/routing/` | **1 approval** (2 for `commit_reveal.py`, `etdc_router.py`, `infra/terraform/`) |
| Branch deletion | Auto-delete on merge | Auto-delete on merge |
| Force-push on `main` | **BANNED** | **BANNED** (GitHub branch protection) |
| Stale branch lifetime | `<12h` | `<3 days` |

### PR Template (Summary)
```markdown
## What & Why
Refs: F-xx / API-xx / R-xx

## Verification Performed
- [ ] Unit/integration tests run locally (paste summary line)
- [ ] Fresh-clone / offline check unaffected (`Rule 03`)
- [ ] Zero raw PIN / plaintext MSISDN / diagnostic MDSW wording (`R-05`, `R-11`)
- [ ] Simulated/illustrative numbers explicitly labelled (`Rule 02`)
```

---

## 5. Semantic Versioning & Release Tagging

Format: `vMAJOR.MINOR.PATCH[-prerelease]` (`SemVer 2.0.0`).

| Tag | Meaning | Target Date |
|---|---|---|
| `v0.1.0-mvp` | **H72 Code Freeze** (all Must `F-01..F-14` excluding `Could` cuts done; demo video recorded from this commit) | **26 Dec 2026 00:00 IST** *(aligns w/ `PROJECT_BRIEF`)* |
| `v0.1.1-submission` | Packaging/README/doc-only hotfixes for final Google Drive ZIP upload (zero untested code edits!) | **26 Dec 2026 20:30 IST** |
| `v0.2.0-sandbox` | Post-shortlist hardening + live Bhashini / OSRM sandbox hooks | **Jan 2027** |
| `v1.0.0-pilot` | **Sundargarh + Khordha 90-day pilot release** (PG 16–18 + PostGIS 3.7, mTLS gateway, STQC review, DLT SMS) | **Q1–Q2 2027** |
| `v1.x.y` / `v2.0.0` | Multi-district rollout, `NAADI-108` (`F-16`), `BIPAD-MESH` (`F-18`) | **H2 2027+** |

**Annotated Tag Rule:** Always push signed/annotated tags:
```bash
git tag -a v0.1.0-mvp -m "RAHAT-SETU v2.1 Hackathon MVP freeze (Team Savyasachi)"
git push origin v0.1.0-mvp
```
Every submission artifact (demo video, PDF deck, Monte Carlo PNG charts) MUST record the exact `git rev-parse --short HEAD` commit hash so judges can reproduce the identical run (`Rule 03`).

---

## 6. `.gitignore` Safety Essentials

Ensure these patterns are committed before the first feature push:
```gitignore
.env
.env.*
!.env.example
*.db
*.sqlite
*.sqlite3
*.sqlite-wal
*.sqlite-shm
*.wav
*.mp3
*.ogg
*.pem
*.key
__pycache__/
.venv/
node_modules/
dist/
playwright-report/
test-results/
data/raw_private/
```
If a secret is accidentally committed, **rotate it immediately** — rewriting history alone does not un-expose a leaked `K_srv` or Exotel/Bhashini key.
