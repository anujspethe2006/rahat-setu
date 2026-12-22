# ADR-0005 — Route Pre-Arrival ACK & `TMS 2.0` Drafts to Existing 24×7 `Arogya Mitra` (PMAM) Desk
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Anuj Pethe & Rishabh Shah** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [ARCHITECTURE](../ARCHITECTURE.md) · [API_SPEC](../API_SPEC.md) · [PROJECT_BRIEF](../../00-overview/PROJECT_BRIEF.md)

---

- **ADR ID:** `ADR-0005`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Anuj Pethe, Rishabh Shah (Lead), Suraj Saggam
- **Related IDs:** `F-06`, `F-08`, `F-10`, `P-04`, `P-05`, `E-02`, `E-03`, `API-04`, `API-05`, `R-01`, `R-03`, `R-07`

## 1. Context & Problem Statement
Emergency-care software routinely dies in Indian district hospitals because it demands **ER nurses or doctors** tap tablets, update bed counts, and fill insurance forms during active resuscitation. Yet Odisha's ~789 GJAY-empanelled private hospitals and public hubs **already staff paid, mandated 24×7 `Arogya Mitra` (PMAM) help desks** whose exact job is cashless beneficiary intake, `TMS 2.0` pre-authorisation, and scheme coordination.

## 2. Decision Drivers
- **Zero added ER-nurse clicks** (`P-05` Dr. Nayak only *reads* a 1-line non-diagnostic notice `M2,H0,B1,U1`).
- **Zero new hospital payroll** (reuse an existing paid shift role → keeps pilot at `₹3.56L/yr`).
- **Reliable ACK & freshness** (`90s` web / `180s` SMS cascade + `4h` shift heartbeat `API-05`).
- **Accountability** against private hospitals gaming `CT:DOWN` (`R-03`).

## 3. Considered Options
1. **Ask ER physicians / charge nurses to manage bed status & ACKs**
2. **Hire a dedicated hospital trauma coordinator for every facility**
3. **Integrate directly into the existing 24×7 `Arogya Mitra` (PMAM) desk (`P-04`)** with a 1-tap `ACCEPT / DECLINE` web UI + `65 B` SMS `AK` fallback.

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| ER nurse / doctor workflow | Direct clinical awareness | Guaranteed adoption failure at 2 AM during mass-casualty rush |
| New dedicated coordinator | Focused staffing | Blows up cost by `₹3–4L/hosp/yr` (unscalable across ~789 hospitals) |
| **Existing `Arogya Mitra` Desk (Chosen)** | Already funded, 24×7, owns `TMS 2.0`/`GJAY` desk, zero new nurse clicks | Shift handovers can forget `4h` pulse (`R-01`) or silently decline (`R-03`) |

## 5. Decision Outcome
**Chosen option:** **Option 3 — Existing `Arogya Mitra` (PMAM) Desk (`F-06`).**

PMAM receives a chime + pre-filled `TMS 2.0` draft **20–60 minutes before arrival** (`90s` web SLA; auto-cascades to `180s` SMS `AK` frame if un-ACKed; auto-offers Backup #2 if timed out). One tap resets the `4h` TTL pulse (`API-05`). Every `DECLINE` logs a structured reason (`CT_DOWN`, `ICU_FULL`, `NO_TRAUMA_TEAM`, `OT_BUSY`) in `E-03` for monthly NHM GJAY audit (`R-03`).

### Consequences
- **Positive:** Immediate deployment across Odisha's GJAY RTA hospitals with zero new salary line; cuts PMAM's `TMS 2.0` typing work rather than adding to it.
- **Negative / Residual Risk:** `>4h` stale pulse decays trust weight & triggers 10s IVR confirm (`R-01`). If a facility accepts digitally yet turns away the ambulance at the gate, paramedic `API-07` logs `turned_away=true` → instant reroute + SHAS/CGRMS `14555` audit (`R-07`).
- **MVP vs v1:** MVP ships full PMAM Desk UI + simulated `90s/180s` cascade; v1 adds real SMS/WhatsApp + IVR escalation.

## 6. Verification / Exit Test
- Playwright E2E test confirms: `ACCEPT` on PMAM desk returns exact `65 B` (`74` septet) `AK` frame and updates `108` paramedic view in `<1s` locally.
- Freshness decay test asserts trust drops strictly after `4h` without `API-05` pulse.
