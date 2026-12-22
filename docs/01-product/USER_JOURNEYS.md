# USER_JOURNEYS — Current-State vs Future-State Flows (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Anuj Pethe (UX & Frontend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [PRD](PRD.md) · [PERSONAS](PERSONAS.md) · [USER_STORIES](USER_STORIES.md) · [UI_SPEC](../02-design/UI_SPEC.md)

All NH-143 timing deltas (`146m → 81m`, `-65m` vs blind CHC trap) are **illustrative worked logistics models** grounded in road distances (~53–54 km Lahunipara → Rourkela) and Odisha's **10 Dec 2026 `108` SOP**; queue/admin times are explicitly marked illustrative (`Rule 02`).

---

## 1. End-to-End NH-143 Crash Scenario (Current-State vs Future-State)

### 1A. Current-State Journey (Broken Hand-Offs & `108` Secondary-Transfer Trap)

```mermaid
flowchart TD
    A["23:10 IST: Unhelmeted 2W crashes on NH-143 (Lahunipara)"] --> B["P-01 Bystander hesitates<br/>(fears summons; 2G keypad; no app)"]
    B -->|"+8m verbal landmarks"| C["108 CAD dispatches ALS blindly to nearest clinic"]
    C -->|"6m drive"| D["CHC Lahunipara (NO 24x7 CT scanner!)"]
    D -->|"DEC 10 2026 SOP:<br/>108 PROHIBITED from secondary transfer"| E["45m+ wait for private ambulance<br/>(+15m admin & family cash scramble)"]
    E -->|"70m secondary drive"| F["Tertiary ER Rourkela (unannounced)<br/>+38m CT queue / +18m admission friction"]
    F --> G["Biometric / Aadhaar check stalls admission<br/>& Rs 1.5L PM-RAHAT Days 2-7 risk"]
    G --> H["Police SI discovers case late;<br/>24h/48h eDAR auth window lapses!"]
    F --> I["P-01 loses Rah-Veer Rs 25k claim<br/>(or bearer SMS receipt hijacked)"]
```

- **Total Illustrative Time-to-Definitive-CT:** **`~146 min`** (6m + 10m + 115m transfer + 15m admin) — **2.4× outside the Golden Hour**.
- **Emotional Low Point:** Family frantic in a dark CHC corridor; paramedic caught between SOP lockout and dying victim.

### 1B. Future-State Journey (`RAHAT-SETU v2.1` Unified Wire)

```mermaid
flowchart TD
    A["23:10 IST: Crash on NH-143 (21.8832, 84.9381)"] --> B["P-01 Missed Call / Odia IVR / 38B SMS<br/>(or P-03/Rakshak 4-Icon PWA <6s)"]
    B -->|"F-02 DIGIPIN 2M2-KC6-K2TM<br/>F-04 SHA-256 Commit (PIN stripped at GW)"| C["80B CR Frame -> Core API (API-01)"]
    C -->|"F-05 Capability-Gated ETDC (M-01)<br/>SKIP CHC Lahunipara (No CT = 146m)"| D["Offer #1 -> JP Hospital Rourkela<br/>(81m ETDC, 128-slice CT, GJAY)"]
    D -->|"F-06 P-04 Arogya Mitra 1-Tap ACCEPT<br/>(90s web / 180s SMS AK frame)"| E["Pre-arrival Alert to P-05 ER (M2,H0,B1,U1)<br/>+ Pre-filled FHIR R4 / TMS 2.0 Draft (F-08)"]
    D -.->|"If declined/timeout"| D2["Cascade -> Backup #2 RGH/Hi-Tech (126m)<br/>+ Log DECLINE for NHM audit (R-03)"]
    C -->|"F-15 Odia SMS Care Card"| F["P-02 Mother knows exact hospital<br/>+ Zero-deposit PM-RAHAT info"]
    E -->|"00:35 IST Arrival"| G["F-07 Zero-Biometric Temp-UUID Admission<br/>+ F-10 2s EMT Drop-Off Check"]
    G -->|"F-04 Single-Use PIN Reveal (TLS primary)"| H["F-09 48h eDAR Clock Starts<br/>(T-6h SL SMS nudge to P-06 SI)"]
    H -->|"2-min verify (API-08)"| I["PM-RAHAT Days 2-7 Unlocked<br/>+ P-01 Rah-Veer Rs 25k queued for DEC"]
```

- **Total Illustrative Time-to-Definitive-CT:** **`~81 min`** (75m direct drive + 6m pre-staged CT queue + 0m ACKed admin) — **`-65 min` vs CHC trap / `-45 min` vs un-ACKed RGH** *(sensitivity: `-25m` at 18m RGH queue; `-7m` at 0m RGH queue)*.

---

## 2. Per-Persona Journey Maps (Current vs Future)

### `P-01` — Ramesh (2G Bystander, NH-143)
```mermaid
journey
    title P-01 Bystander Experience (Current vs RAHAT-SETU)
    section Current State
      Witness crash, hesitate (summons fear): 1: P-01
      Call 108, explain culvert landmark 5 min: 2: P-01
      Asked for Aadhaar/name for Rah-Veer: 1: P-01
      Leave scene anxious, no receipt: 1: P-01
    section RAHAT-SETU v2.1
      Missed call -> Odia IVR (3 keys, <45s): 5: P-01
      Cell-sector + DIGIPIN auto-pinned: 5: P-01
      Get 6-digit PIN receipt (s.134A safe): 5: P-01
      Reveal only if choosing Rs 25k later: 4: P-01
```
- **Moment of Truth:** The first **10 seconds** after the callback voice says in calm Odia: *"Press 1 for bike/head, 2 for bleeding, 3 for unconscious. Your phone number is kept sealed."*
- **Edge Cases:** Zero-bar dead zone (`R-02` → `sms:` queues locally until 1 bar returns); wrong keypress (replay prompt once, default operator callback); bystander leaves before ambulance arrives (EMT receives PIN via `P-01` SMS later or hospital logs `COMMITTED` without blocking victim care!).

### `P-02` — Bikash & Mother (Victim & Family)
```mermaid
journey
    title P-02 Victim & Family Experience (Current vs RAHAT-SETU)
    section Current State
      Wait at CHC with no CT scanner: 1: P-02
      Scramble private ambulance & cash deposit: 1: P-02
      Mother calls 4 relatives guessing hospital: 1: P-02
      Biometric check stalls cashless card: 1: P-02
    section RAHAT-SETU v2.1
      Direct routing to CT-ready GJAY hospital: 5: P-02
      Mother gets Odia SMS w/ exact hospital: 5: P-02
      Zero-biometric Temp-UUID admission: 5: P-02
      PM-RAHAT Days 2-7 secured via eDAR: 4: P-02
```
- **Moment of Truth:** Mother receives the Odia SMS (`F-15`) naming **JP Hospital, Dandiapali, Rourkela** with `₹1.5L cashless` note *before* she leaves Sambalpur.
- **Edge Cases:** Unidentified victim with no family phone (`Temp-UUID` stays active; police/ABHA link updated later without stopping care); victim wakes up and requests family SMS later (manual trigger from `P-04` desk).

### `P-03` — Prakash (`108` EMRI Paramedic)
```mermaid
journey
    title P-03 Paramedic Experience (Current vs RAHAT-SETU)
    section Current State
      CAD picks nearest non-CT CHC (trap): 1: P-03
      Call hospital ward boys on personal phone: 2: P-03
      Gate refusal at 01:30 IST, argue at bay: 1: P-03
    section RAHAT-SETU v2.1
      1-line order: SKIP CHC -> JP Rourkela: 5: P-03
      Confirm ACKed CT bay live in cab: 5: P-03
      2-tap drop-off check (CT worked? Y/N): 5: P-03
      Single-use PIN reveal at TLS desk: 4: P-03
```
- **Moment of Truth:** Seeing `SKIP CHC Lahunipara (No CT — 108 Transfer Ban)` alongside a green **`ACK'd — JP Hospital`** chip.
- **Edge Cases:** Hospital refuses at gate despite `ACK` (`R-07` → EMT taps `Turned Away` in `F-10` → instant reroute to RGH/Hi-Tech + `14555` audit log); PIN typed incorrectly (`≤5` tries before `LOCKED`, zero impact on victim admission).

### `P-04` — Sunita (`Arogya Mitra` PMAM Desk)
```mermaid
journey
    title P-04 Arogya Mitra Experience (Current vs RAHAT-SETU)
    section Current State
      Unannounced ER trauma arrival: 1: P-04
      Manual TMS 2.0 typing + face-auth fail: 2: P-04
      Chase police station for MLC on Day 2: 2: P-04
    section RAHAT-SETU v2.1
      Chime + 1-card view 45m early: 5: P-04
      Verify CT/ICU & 1-tap ACCEPT (<90s): 5: P-04
      TMS 2.0 + FHIR R4 draft pre-filled: 5: P-04
      Watch 48h eDAR clock auto-nudge SI: 5: P-04
```
- **Moment of Truth:** Auto-populating `FHIR R4` + `TMS 2.0` JSON draft (`F-08`) with zero re-typing of `DIGIPIN`, time, or hospital code.
- **Edge Cases:** Power/ISP outage at desk (`F-06` auto-falls back from `90s` web SLA to `180s` SMS `AK` frame!); genuine CT breakdown at 02:00 AM (`DECLINE` with code `CT_DOWN` cascades instantly to backup #2 and flags amber `CT_DOWN` for next 4h).

### `P-05` — Dr. Nayak (ER Trauma Physician)
```mermaid
journey
    title P-05 ER Physician Experience (Current vs RAHAT-SETU)
    section Current State
      Surprised at stretcher arrival: 1: P-05
      Wait 38m for CT warm-up & blood crossmatch: 2: P-05
      Zero notes from bounced clinic: 1: P-05
    section RAHAT-SETU v2.1
      Non-diag M2/H0/B1/U1 notice 45m early: 5: P-05
      CT bay & airway team staged pre-arrival: 5: P-05
      Zero clicks added to ER physician: 5: P-05
```
- **Moment of Truth:** Receiving a clean, non-diagnostic 4-chip pre-arrival card (`2W · No Helmet · Bleed · Unresp. — Reported`) **zero** times interrupting clinical work with mandatory software clicks.
- **Edge Cases:** Bystander inaccurately reports `U1` (unresponsive) when victim is alert — banner explicitly reads **`UNVERIFIED BYSTANDER REPORT`** so physician treats it purely as logistics preparedness, never diagnosis.

### `P-06` — SI Biswal (Lahunipara PS, `eDAR` Officer)
```mermaid
journey
    title P-06 Police SI Experience (Current vs RAHAT-SETU)
    section Current State
      Late hospital PRO call at 23:00 IST: 1: P-06
      Retype GPS/hospital ID into eDAR: 2: P-06
      48h lapse friction w/ Collectorate: 1: P-06
    section RAHAT-SETU v2.1
      Pre-filled eDAR row + DIGIPIN on desk: 5: P-06
      T-6h SL SMS nudge prevents lapse: 5: P-06
      2-min check + 1-tap Authenticate: 5: P-06
      Auto-queue genuine Rah-Veer claim: 4: P-06
```
- **Moment of Truth:** Receiving the `62 B` `SL` SMS frame at `T-6h` (`REM:06H | LV:RED | EDAR:PEND`) and clearing it in 2 minutes instead of a collectorate memo.
- **Edge Cases:** Staged crash suspicion (`R-04` → SI clicks `HOLD FOR REVIEW` instead of `AUTHENTICATE`; escalates to DEC without blocking emergency stabilization Days 1–2); officer on patrol offline (`SL` SMS still lands on 2G network!).

---

## 3. Cross-Journey Failure & Recovery Matrix (`Rule 02` Operational Flows)

| Trigger Event | System Response | Personas Impacted | State Transition |
|---|---|---|---|
| **Hospital pulse stale `>4h` (`R-01`)** | Decay freshness weight; require 10s voice confirm or SMS `AK` before locking primary | `P-03`, `P-04` | `E-02` badge → `STALE`; `E-03.skip_reason = PULSE_STALE_4H` |
| **Zero-bar dead zone (`R-02`)** | `F-03` PWA queues `sms:` draft; sends `38 B` `2G-TXT` automatically when 1 bar returns | `P-01`, `P-03` | Client `OUTBOX_QUEUED → SENT` |
| **90s Web ACK timeout** | Auto-send `SMS` fallback (`180s`); if still un-ACKed, cascade offer to Backup #2 | `P-04`, `P-03` | `E-03.status: OFFERED → EXPIRED` (new offer row created) |
| **Gate turn-away (`R-07`)** | `P-03` taps `Turned Away` in `F-10` → instant reroute + `CGRMS 14555` audit draft | `P-03`, `P-02`, `P-04` | `E-06.turned_away = true`; `E-04` chained event |
| **Wrong PIN ×5 (`R-04`)** | Lock claim reveal without blocking patient care or `eDAR` clock | `P-01`, `P-04`, `P-06` | `E-01.reveal_state: COMMITTED → LOCKED` |
| **Noisy Odia ASR (`R-06`)** | Timeout `>3s` or low conf → switch smoothly to 4-tap icons `<6s` | `P-01`, `P-03` | Same `incident_id` retained; GPS/`DIGIPIN` preserved |
