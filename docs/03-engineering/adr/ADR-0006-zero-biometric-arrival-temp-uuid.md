# ADR-0006 — Zero-Biometric Arrival Using `Temp-UUID → ABHA` Progressive Admission
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [DATA_MODEL](../DATA_MODEL.md) · [API_SPEC](../API_SPEC.md) · [INTEGRATIONS](../INTEGRATIONS.md) · [PROJECT_BRIEF](../../00-overview/PROJECT_BRIEF.md)

---

- **ADR ID:** `ADR-0006`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe
- **Related IDs:** `F-07`, `F-08`, `F-09`, `P-02`, `P-04`, `E-01`, `E-07`, `API-01`, `API-09`, `R-10`

## 1. Context & Problem Statement
Unconscious, bleeding, or head-injured crash victims (e.g., `P-02` Bikash, 24, unhelmeted 2W rider) arrive at ER gates **without Aadhaar cards, working thumbs for biometric scanners, or intact faces for facial auth**. Mandatory gate biometrics or upfront KYC directly delay Golden Hour CT/resuscitation and drove India's **biometric-rollback policy adjustments under `PM-RAHAT` (Feb 2026)**. Simultaneously, hospitals need a stable, deduplicatable case reference so `TMS 2.0`, `eDAR`, and `FHIR R4` don't splinter into orphan records.

## 2. Decision Drivers
- **Zero gate deposit / zero biometric block** at ER admission (`PM-RAHAT` ₹1.5L/7d cashless mandate).
- **`DPDP Act 2023` data minimization** (never collect sensitive identity data until legally necessary).
- **Clean later binding** to `ABHA` / `PM-RAHAT` beneficiary record once victim stabilises or family arrives.
- **Zero downtime** if ABDM / UIDAI servers are unreachable at 2 AM.

## 3. Considered Options
1. **Mandatory Aadhaar biometric / OTP KYC at hospital gate**
2. **Free-text "Unknown Male #14" paper MLC log** (hard to reconcile with `eDAR` / `TMS 2.0`)
3. **Zero-Biometric `Temp-UUID → ABHA` Progressive Admission:** mint immutable `temp_victim_uuid` (`UUIDv4`) at commit (`API-01`), emit NRCeS `FHIR R4` `Patient.identifier` bound solely to `urn:odisha:temp-uuid`, unlock Day 1 stabilisation immediately, and link `ABHA` / KYC asynchronously **post-stabilisation** alongside the `24h/48h eDAR` police SLA.

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| Mandatory gate biometrics | Immediate KYC | Fails on unconscious/injured victims; violates Golden Hour & `PM-RAHAT` biometric-rollback intent |
| Paper "Unknown #14" | Zero tech dependency | Breaks `TMS 2.0` pre-auth & stalls `24h/48h eDAR` police matching |
| **`Temp-UUID → ABHA` (Chosen)** | Instant admission, zero biometric block, ABDM-ready `FHIR R4` interoperability, `DPDP`-minimized | Requires reconciliation step by PMAM/family during Days 1–2 for final `ABHA`/benefit binding |

## 5. Decision Outcome
**Chosen option:** **Option 3 — Zero-Biometric Arrival with `Temp-UUID → ABHA` (`F-07`).**

Every `incidents` row (`E-01`) receives a unique `temp_victim_uuid` at creation. Neither fingerprint, iris, facial template, nor Aadhaar number is collected, transmitted, or stored in `RAHAT-SETU v2.1` during pre-arrival or ER admission. The `FHIR R4` bundle (`API-09`) exports `temp_victim_uuid` as `Patient.identifier` and omits bystander `commit_hash` / `msisdn_hmac`. Post-stabilisation, the PMAM links `ABHA` directly inside `TMS 2.0` / hospital HIS (v1 ABDM Milestone M1/M2 adapter).

### Consequences
- **Positive:** Guarantees no crash victim waits on a biometric scanner; protects hospitals and state from `DPDP` over-collection liability; survives UIDAI/ABDM outages seamlessly.
- **Negative / Residual Risk:** If a victim remains unidentified past `48h`, `eDAR` police verification relies on MLC/photo protocols outside `RAHAT-SETU` (`R-10` mitigated by `T-6h` SI nudge + pre-filled `DIGIPIN`/geo packet).
- **MVP vs v1:** MVP generates and validates `temp_victim_uuid` across DB + `FHIR R4` bundle; v1 adds optional post-stabilisation ABDM HFR/ABHA sandbox linking.

## 6. Verification / Exit Test
- Schema test asserts `E-01` and `API-09` contain **zero** fields named `aadhaar`, `biometric`, `fingerprint`, or `face_template`, and `Patient.identifier` carries `urn:odisha:temp-uuid`.
- `FHIR R4` export test asserts neither `commit_hash` nor `msisdn_hmac` appears anywhere in the serialized `fhir_bundle`.
