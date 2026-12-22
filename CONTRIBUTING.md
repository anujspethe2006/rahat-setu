# Contributing to RAHAT-SETU v2.1

1. Read [PROJECT_BRIEF.md](docs/00-overview/PROJECT_BRIEF.md) and [ENVIRONMENT_SETUP.md](docs/03-engineering/ENVIRONMENT_SETUP.md).
2. **Branching:** Trunk-based (`main` protected during H60–H92 freeze); branch names `feat/F-xx-short-slug`, `fix/bug-slug`, `docs/doc-slug`.
3. **Commits:** Conventional Commits (`feat(codec): add 38B 2G-TXT parser`, `test(security): block 6th PIN attempt`).
4. **PR Checklist:** `ruff` / `eslint` green · `pytest` unit + security tests pass · no plaintext PII/PINs in logs · non-diagnostic wording check (`MDSW`) · relative links valid · `SIMULATED_SEED` tag intact.
5. **Definition of Done:** Matches acceptance criteria in `docs/01-product/USER_STORIES.md`, runs offline without paid keys, updated in `CHANGELOG.md`.
