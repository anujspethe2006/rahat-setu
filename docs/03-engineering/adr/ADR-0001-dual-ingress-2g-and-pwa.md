# ADR-0001 — Dual Ingress: Zero-App 2G (Missed-Call / Odia IVR / `<160B` SMS) + `<50 KB` Field PWA
> Project: **RAHAT-SETU v2.1** · Owner: **Team Savyasachi — Rishabh Shah & Anuj Pethe** · Status: **Accepted** · Last updated: **2026-12-23**
> Related: [ARCHITECTURE](../ARCHITECTURE.md) · [API_SPEC](../API_SPEC.md) · [INTEGRATIONS](../INTEGRATIONS.md) · [PROJECT_BRIEF](../../00-overview/PROJECT_BRIEF.md)

---

- **ADR ID:** `ADR-0001`
- **Status:** `Accepted`
- **Date:** `2026-12-23`
- **Deciders:** Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe
- **Related IDs:** `F-01`, `F-02`, `F-03`, `F-13`, `F-18`, `API-01`, `API-02`, `E-08`, `R-02`, `R-06`, `R-08`, `R-11`

## 1. Context & Problem Statement
Rural mining and highway corridors such as **Sundargarh NH-143** suffer severe night-time crash lethality (`50.7` Odisha severity vs `36.7` India 2025). Typical first witnesses (`P-01`, e.g., dhaba owners or truckers) carry **2G keypad phones**, speak **Odia**, have zero pre-installed emergency app, and will not download a 40 MB APK during a fatal bleed. Conversely, repeat responders (`30k Project Rakshak` volunteers, toll staff, `108` crews) carry budget Android phones that benefit from instant 4-icon offline capture and GPS-pinned `DIGIPIN`.

## 2. Decision Drivers
- **Zero cold-start barrier:** First-time bystander triggers in `<15s` with **no smartphone, no data pack, and no app install**.
- **Patchy 2G survival:** Every wire frame must fit inside a **single GSM-7 SMS (`≤160` septets)**.
- **No accidental lock-in to noisy ASR:** Highway noise degrades Odia ASR (`~15–45%` WER, `R-06`).
- **Low telecom cost:** `₹20,060/yr` DLT SMS + `₹25,744/yr` Exotel IVR for a 1-district pilot.

## 3. Considered Options
1. **Smartphone-only native app (Android/iOS)** (like GoodSAM-style volunteer clones)
2. **2G-only IVR / SMS** (no PWA)
3. **Dual Ingress:** Zero-app 2G (`missed call → 3-key Odia IVR` or `38 B 2G-TXT` SMS) **plus** pre-cached `<50 KB` gzipped React PWA (`F-03`) with `sms:` fallback for repeat responders.

## 4. Comparison Matrix
| Option | Good | Bad / Trade-Off |
|---|---|---|
| Smartphone-only app | Rich GPS, camera, UI | Completely fails for 2G keypad bystanders & cold-start strangers |
| 2G-only IVR / SMS | Universal reach | Slower for `Rakshak` / EMTs; cell-sector accuracy coarser than phone GPS |
| **Dual Ingress (Chosen)** | Universal bystander reach + fast GPS/offline queue for repeat responders; single canonical `RS2` protocol | Two thin ingress parsers (`API-01` & `API-02`) + DLT template approval |

## 5. Decision Outcome
**Chosen option:** **Option 3 — Dual Ingress (`F-01` + `F-03`).**

Both paths converge onto the identical `RS2` ASCII frame set (`CR` **80 B / 89 GSM-7 septets**, `2G-TXT` **38 B / 38 septets**, `RV-SMS` **32 B / 36 septets**, `AK` **65 B / 74 septets**, `SL` **62 B / 69 septets**) and `POST /v2/incidents/commit` (`API-01`). If the PWA loses data connectivity for `>30s`, it launches the native `sms:` URI scheme so the OS SMSC outbox delivers when 2G returns (`R-02`).

### Consequences
- **Positive:** Zero citizen hardware; works on `₹1,200` keypad phones; keeps pilot telecom under `₹46k/yr`.
- **Negative / Residual Risk:** True zero-bar ghat/forest dead zones still queue until signal returns (`R-02` → Phase-2 `BIPAD-MESH` 865 MHz LoRa, `F-18`). SMS flood/wallet drain mitigated via `12 req/min` per-HMAC token bucket (`R-08`).
- **MVP vs v1:** MVP runs local webhook simulator + working `<50 KB` offline PWA; v1 connects Exotel DLT trunk + `112` Android ELS.

## 6. Verification / Exit Test
- Unit test `test_sms_codec.py` asserts exact ASCII bytes (`80/38/32/65/62 B`) and GSM-7 septet counts (`≤160`) on all five frames.
- Vite production build check asserts compressed PWA shell `<50 KB` gzipped.
