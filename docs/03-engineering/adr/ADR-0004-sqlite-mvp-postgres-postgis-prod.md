# ADR-0004 — SQLite `3.46+` (MVP Zero-Config) and PostgreSQL `16–19.0` + PostGIS `3.7.0` (Production)
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Suraj Saggam & Rishabh Shah** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [DATA_MODEL](../DATA_MODEL.md) · [TECH_STACK](../TECH_STACK.md) · [ARCHITECTURE](../ARCHITECTURE.md)

---

- **ADR ID:** `ADR-0004`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Suraj Saggam, Rishabh Shah (Lead)
- **Related IDs:** `E-01`–`E-10`, `F-05`, `F-12`, `F-14`, `R-09`, `R-12`

## 1. Context & Problem Statement
Hackathon judges clone our repo onto laptops (often Windows/macOS without Docker or PostGIS installed) and expect **one-command offline startup** matching our demo video (`Rule 03`). In contrast, the 90-day pilot and 30-district production rollout need **concurrent row locks** (`SELECT ... FOR UPDATE`), **PostGIS GiST spatial indexing** for `±500m` deduplication and proximity lookups, and **strict DB-level append-only grants** on `audit_events` (`E-04`).

## 2. Decision Drivers
- **MVP:** Zero Docker/external DB prerequisite; fast fresh-clone verification before `26 Dec 2026` deadline (`R-12`).
- **Production:** ACID concurrency, India `ap-south-1` managed RDS parity (`PG 16–18`) + self-hosted/MeghRaj `PG 19.0` + `PostGIS 3.7.0`, low cost (`$35.77/mo` `db.t3.small`).
- **Single codebase:** Avoid maintaining two divergent schemas.

## 3. Considered Options
1. **PostgreSQL + PostGIS everywhere (Docker required for MVP)**
2. **SQLite everywhere (even in production)**
3. **Dual-target SQLAlchemy `2.x` repository:** SQLite `3.46+` WAL for MVP/CI unit tests; PostgreSQL `16–19.0` + PostGIS `3.7.0` for staging/production (`RDS PG 16–18` parity checked).

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| PG+PostGIS only | Zero dialect drift | Fails one-command judge clones without Docker; slower hackathon iteration |
| SQLite only | Tiny footprint | Single-writer lock contention, no native PostGIS GiST, weaker RBAC (`REVOKE UPDATE, DELETE`) |
| **Dual-target (Chosen)** | Zero-config offline MVP **plus** full PostGIS/ACID/WORM readiness for `ap-south-1` & NIC MeghRaj | Small dialect adapter layer for `GEOGRAPHY(POINT,4326)` vs `(lat, lon)` + Haversine & `BEGIN IMMEDIATE` |

## 5. Decision Outcome
**Chosen option:** **Option 3 — SQLite `3.46+` MVP + PostgreSQL `16–19.0` / PostGIS `3.7.0` Production.**

No PostgreSQL-19-only syntax is used in migrations so managed AWS RDS (`16–18`) and self-hosted `19.0` share identical Alembic DDL (`DATA_MODEL.md`). Spatial lookups run through a single `geo_repo` interface (PostGIS `ST_DWithin` in prod; bbox + exact Python Haversine in SQLite).

### Consequences
- **Positive:** Fresh clone → `uvicorn` runs immediately with zero internet; production gets full ACID + GiST + `REVOKE` protection on `E-04`.
- **Negative / Residual Risk:** Subtle dialect bugs if SQLite-only code skips CI — mitigated by running the same `pytest` suite against both SQLite and PG+PostGIS service container in GitHub Actions (v1).
- **MVP vs v1:** MVP ships seeded `./data/rahat_setu.db`; v1 provisions RDS PG `16–18` (`db.t3.small`, `ap-south-1`) via Terraform.

## 6. Verification / Exit Test
- Both `DATA_MODEL.md` DDL and Alembic `0001_init.py` avoid vendor-specific PG-19 features and pass SQLite WAL concurrency test for atomic single-use `reveal` (`10` parallel requests → exactly `1` returns `200`, `9` return `409`).
