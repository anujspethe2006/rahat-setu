# UI_SPEC — Screen Layouts, Wireframes & States (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Anuj Pethe (UX & Frontend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [DESIGN_SYSTEM](DESIGN_SYSTEM.md) · [USER_JOURNEYS](../01-product/USER_JOURNEYS.md) · [METRICS](../01-product/METRICS.md) · [FRONTEND](../03-engineering/FRONTEND.md)

> **Scope Note (3-View vs 4-View Console):** `PROJECT_BRIEF.md` §7 summarizes a "3-view ops console + `<50 KB` PWA" (Dispatch Race, PMAM Desk, Police SI SLA). To give judges and security reviewers full live inspection of `F-04` (Commit-Reveal tamper test), `F-08` (`FHIR R4` bundle), `F-14` (hash chain), and `F-15` (Family Odia SMS), this spec documents **4 console views** (Views 1–4; View 4 may ship as a dedicated tab/drawer inside the console) **plus the `<50 KB` Field PWA (View 5) & 2G SMS/IVR Simulator Card**.

---

## Navigation Shell (Shared Console Top Bar)
```text
+---------------------------------------------------------------------------------------+
| RAHAT-SETU v2.1  [1 Race] [2 PMAM Desk] [3 Police SLA] [4 Verify/Audit] | [PWA]      |
| Non-MDSW Logistics Only (CDSCO Jul 2026)   [SIMULATED_SEED]   [OR | HI | EN]  ●API OK |
+---------------------------------------------------------------------------------------+
```
- **API Status Pill:** Queries `API-12` (`GET /v2/health`) every 15s (`●API OK` emerald `#047857` / `●OFFLINE DEMO` amber `#F59E0B`).
- **Mandatory Banner:** `SIMULATED_SEED` cannot be dismissed while `FF_SIMULATED_SEED_BADGE=true`.

---

## View 1 — Split-Screen Dispatch Race (`F-11`, `F-05`, `F-02`) · *Dark Mode `#071030`*
- **Purpose:** Instant visual proof contrasting `Blind Nearest` (`108` transfer-ban trap) vs `RAHAT-SETU` capability-gated `ETDC` routing on real NH-143/NH-16 corridor GeoJSON.
- **ASCII Wireframe (1280×720+):**
```text
+---------------------------------------------------------------------------------------+
| CORRIDOR: [Sundargarh NH-143 v]  CRASH: 2M2-KC6-K2TM  FLAGS: [M2][H0][B1][U1]         |
| RGH QUEUE: ( ) 0m   ( ) 18m   (*) 38m      [ ▶ START RACE ] [ 1× | 4× | 10× ] [RESET] |
+-------------------------------------------+-------------------------------------------+
| BLIND NEAREST (Legacy Static CAD)         | RAHAT-SETU v2.1 (ETDC + Dec 10 Guardrail) |
|                                           |                                           |
|  [ MapLibre GL Offline Corridor Map ]     |  [ MapLibre GL Offline Corridor Map ]     |
|   ● Crash (Lahunipara)                    |   ● Crash (Lahunipara)                    |
|   └─6m─► [✕ CHC Lahunipara - NO CT!]      |   ✕ SKIP CHC Lahunipara (108 Xfer Ban!)   |
|          (+45m pvt wait + 70m 2nd drive)  |   └─75m direct─► [★ JP Hospital Rourkela] |
|          └─────────► [RGH/Hi-Tech]        |                  (128-slice CT, GJAY, ACK)|
|                                           |                                           |
|  TIMER: 146:00 min   [TRANSFER TRAP]      |  TIMER:  81:00 min   [SAVED -65m / -45m]  |
|  Drive 6m + Q 10m + 2ndX 115m + Adm 15m   |  Drive 75m + Q 6m + 2ndX 0m + Adm 0m      |
+-------------------------------------------+-------------------------------------------+
| RANKED OFFER AUDIT (API-03, M-01 — SIMULATED CORRIDOR MODEL):                         |
| #1 JP Hospital RKL   81m  CT:Y ICU:4  GJAY:Y  FRESH (22m)  -> RECOMMENDED             |
| #2 RGH/Hi-Tech RKL  126m  CT:Y ICU:2  GOVT    UN-ACKED     -> BACKUP #2 (-45m margin) |
| #3 CHC Lahunipara   146m  CT:N        GOVT    SKIP         -> NO_CT_108_TRANSFER_TRAP |
+---------------------------------------------------------------------------------------+
```
- **Components:** Corridor dropdown, Flag chips, RGH Queue sensitivity radio (`0m`/`18m`/`38m` → `-7m`/`-25m`/`-45m`), dual MapLibre GL canvases, synced stopwatch, ranked offer table.
- **States:** *Empty:* waits with corridor pin & `Select flags or press Start Race`. *Loading:* subtle `Computing ETDC…` (<150ms). *Error:* `GeoJSON missing — fallback linear schematic active`. *Offline:* 100% functional using local GeoJSON tiles. *Success:* highlights winner card (`#047857` border) + delta badge.
- **Analytics Events:** `routing.computed`, `race.demo_played`.

---

## View 2 — `Arogya Mitra` (PMAM) 1-Tap ACK & Zero-Biometric Desk (`F-06`, `F-07`, `F-08`, `F-10`, `F-15`) · *Light Mode `#F8FAFC`*
- **Purpose:** Zero-new-headcount workspace for `P-04` (`Sunita`) — handles `90s` web / `180s` SMS ACK, `4h` shift pulse, zero-biometric `Temp-UUID` admission, `FHIR R4` draft export, and EMT 2s drop-off check (`F-10`).
- **ASCII Wireframe (1280×720):**
```text
+---------------------------------------------------------------------------------------+
| JP Hospital, Dandiapali (JPRKL01)  |  PULSE: ● FRESH (22m ago / 4h TTL) [UPDATE PULSE]|
+---------------------------------------------------+-----------------------------------+
| INCOMING PRE-ARRIVAL OFFER   [OFFERED · 01:14]    | SHIFT HEARTBEAT (API-05, 1-Tap)   |
| Case: OD-SNG-26-08841   ETA: 75 min  DIGIPIN:     |  24x7 CT:  [● WORKING] [  DOWN ]  |
| 2M2-KC6-K2TM  (NH-143, Lahunipara)                |  ICU Free: [ - ]  4  [ + ]        |
|                                                   |  CT Queue: [ 6 ] min              |
| UNVERIFIED BYSTANDER FLAGS (Non-Diagnostic!):     |  Blood Bk: [● READY  ] [  LOW  ]  |
|  [M2: 2W]  [H0: No Helmet]  [B1: Bleed] [U1: Unr] |          [ SAVE SHIFT PULSE ]     |
|                                                   +-----------------------------------+
| [ ✓ ACCEPT (90s SLA) ]  [ ✕ DECLINE ▾ (reason) ] | ZERO-BIOMETRIC ADMISSION (F-07)   |
| Fallback SMS AK (65B): RS2|AK|OD-SNG-26-08841|... |  Temp-UUID: TMP-98A4 -> ABHA later|
+---------------------------------------------------+  PM-RAHAT: Rs 1.5L/7d ELIGIBLE    |
| ER PHYSICIAN STRIP (P-05 Wall View, 0 Clicks!):   |  Biometric Gate: [EXEMPT]         |
|  Prepare CT Bay / Airway / Blood — Arrive ~00:35  |  [EXPORT FHIR R4 / eDAR / TMS 2.0]|
+---------------------------------------------------+-----------------------------------+
| EMT DROP-OFF CHECK (F-10, 2-Tap Modal):  CT Worked? [Y][N]  Turned Away? [Y][N] [LOG] |
| FAMILY SMS PREVIEW (F-15, OR/HI/EN): "JP Hospital, Dandiapali — PM-RAHAT Cashless..." |
+---------------------------------------------------------------------------------------+
```
- **Components:** Live ACK countdown bar (`90s` web → transitions visually to `180s SMS fallback`), reason-code decline select (`CT_DOWN`, `NO_ICU`, `NO_SURGEON`, `DIVERT`), 1-tap pulse card, Zero-Biometric badge (`Temp-UUID`), `FHIR R4` download button, `F-10` 2-tap modal trigger, `F-15` SMS preview card.
- **States:** *Empty:* `No active trauma offers — Desk standby (Pulse FRESH)`. *Loading:* spinner inside clicked button (disabled). *Error:* `ACK failed — retry or send AK SMS frame`. *Offline:* shows exact `65 B` `RS2|AK|...` SMS text to reply manually. *Success:* green `ACCEPTED — Pre-arrival card live for ER & Family`. *Stale Pulse (>4h):* amber `#F59E0B` header banner `STALE — 10s voice confirm required`.
- **Analytics Events:** `offer.sent`, `offer.acked`, `offer.expired_cascade`, `hospital.pulse_updated`, `admission.zero_bio_created`, `dropoff.verified`, `fhir.bundle_exported`, `family.sms_previewed`.

---

## View 3 — Police SI `eDAR` 24h/48h SLA Dashboard (`F-09`, `F-08`, `F-02`) · *Light Mode `#F8FAFC`*
- **Purpose:** Lets `P-06` (`SI Biswal`) clear pending `PM-RAHAT` cases in ~2 minutes before the **`24h` (Amber) / `48h` (Red)** authentication clock expires.
- **ASCII Wireframe (1280×720):**
```text
+---------------------------------------------------------------------------------------+
| Lahunipara PS (PS:LAHN) — eDAR Authentication Queue        Filter: [ALL][RED][AMBER]  |
| Summary: [ 1 Urgent <6h ]   [ 2 Pending ]   [ 4 Authenticated ]   [ 0 Lapsed ]        |
+---------------------------------------------------------------------------------------+
| CASE ID         | DIGIPIN       | TIER | SLA LEFT  | TMS 2.0 DRAFT  | ACTION          |
|-----------------+---------------+------+-----------+----------------+-----------------|
| OD-SNG-26-08841 | 2M2-KC6-K2TM  | RED  | 05:42:18! | TMS-SNG-08841  | [REVIEW & AUTH] |
| OD-SNG-26-08839 | 2M2-K39-JPPP  | AMB  | 17:12:04  | TMS-SNG-08839  | [REVIEW & AUTH] |
| OD-SNG-26-08831 | 2M2-KC6-K1AB  | RED  | DONE (11h)| TMS-SNG-08831  | [✓ AUTHENTIC.]  |
+---------------------------------------------------------------------------------------+
| SELECTED CASE DRAWER: OD-SNG-26-08841 (Pre-filled — Zero Re-typing!)                  |
|  Coords: 21.8832, 84.9381  |  Hospital: JP Hospital RKL  |  Temp-UUID: TMP-98A4       |
|  MOI (reported): 2W, No Helmet  |  Rah-Veer: COMMITTED (H[0:24] sealed, no MSISDN!)   |
|  T-6h SL SMS FRAME (62 B): RS2|SL|OD-SNG-26-08841|PS:LAHN|LV:RED|REM:06H|EDAR:PEND|...|
|  [ ✓ AUTHENTICATE eDAR (Unlocks Days 2-7) ]   [ ⚠ HOLD FOR REVIEW (Fraud/DEC) ]       |
+---------------------------------------------------------------------------------------+
```
- **Components:** Tier filter chips, tabular-numeral SLA countdown table, pre-filled drawer, `62 B` `SL` SMS preview, `Authenticate` vs `Hold for Review` actions.
- **States:** *Empty:* `All PM-RAHAT cases authenticated — 0 SLA risks`. *Loading:* skeleton rows. *Error:* `SSO/API error — verify connection`. *Offline:* read-only cached queue + `SL` SMS log notice. *Success:* row moves to `AUTHENTICATED`, clock stops, badge shows `Days 2–7 Unlocked + Rah-Veer DEC Ready`.
- **Analytics Events:** `edar.sla_nudge_sent`, `edar.authenticated`.

---

## View 4 — `Rah-Veer` Commit-Reveal, Frame Codec & Hash-Chained Audit Inspector (`F-04`, `F-01`, `F-14`, `F-08`) · *Dark Mode `#071030`*
- **Purpose:** Transparent cryptographic proof console for judges, security auditors, and `P-04`/`P-03` TLS reveal desk — demonstrates **hijack rejection**, **single-use atomic reveal**, **`5/yr` cap**, **exact GSM-7 byte frames**, **PII-stripped `FHIR R4` JSON**, and **tamper-evident `E-04` chain verification**.
- **ASCII Wireframe (1280×720):**
```text
+---------------------------------------------------------------------------------------+
| INCIDENT: OD-SNG-26-08841   STATE: [COMMITTED]   TRIES: 1 / 5   CAP 2026: 1 / 5       |
+-------------------------------------------+-------------------------------------------+
| 1. COMMIT-REVEAL TESTER (API-06, TLS)     | 2. GSM-7 WIRE FRAMES (E-08, <160 B!)      |
|  Hash H[0:24] (public in transit):        |  CR     [80 B]: RS2|CR|396cfedb...|T6b2...|
|   396cfedb44971d30c330a335                |  2G-TXT [38 B]: RS2 21.8832 84.9381 ...   |
|  Enter 6-Digit PIN: [ 000000 ]            |  RV-SMS [32 B]: RS2|RV|OD-SNG-...|OK      |
|  [ REVEAL ONCE ]  [ SIMULATE HIJACK ]     |  AK     [65 B]: RS2|AK|OD-SNG-...|T6b2...|
|  Last Result:                             |  SL     [62 B]: RS2|SL|OD-SNG-...|AUTH:1  |
|   ✕ 403 INVALID_PREIMAGE (try 1/5 logged) |  *Raw PIN stripped at GW memory (R-11)*   |
+-------------------------------------------+-------------------------------------------+
| 3. HASH-CHAINED AUDIT TIMELINE (API-10, E-04)        [ VERIFY CHAIN ]  ● CHAIN VALID  |
|  #1 INCIDENT_COMMITTED  prev:0000...  hash:a9f3...  23:10:00  GW_2G                   |
|  #2 OFFER_CREATED       prev:a9f3...  hash:c182...  23:10:01  ROUTER_M01              |
|  #3 OFFER_ACCEPTED      prev:c182...  hash:4d09...  23:11:15  PMAM_JPRKL01            |
|  #4 REVEAL_INVALID_TRY  prev:4d09...  hash:77be...  00:35:10  TLS_DESK                |
+---------------------------------------------------------------------------------------+
| 4. FHIR R4 BUNDLE INSPECTOR (API-09)  [✓ NO HELPER MSISDN/PIN/HASH]  [DOWNLOAD JSON]  |
+---------------------------------------------------------------------------------------+
```
- **States:** *Locked (`tries == 5`):* red banner `423 REVEAL_LOCKED — Patient Care Unaffected`. *Revealed:* emerald `200 REVEALED — 2nd attempt blocked (409 ALREADY_REVEALED)`. *Tampered DB Row:* red `CHAIN BROKEN at seq_id #3`. *Cap Hit:* amber `CAP_EXCEEDED_HOLD (6th/yr -> DEC review)`.
- **Analytics Events:** `rahveer.reveal_attempted`, `audit.chain_checked`, `fhir.bundle_exported`.

---

## View 5 — `<50 KB` 4-Icon Field PWA (`F-03`, `F-02`, `F-13`) · *Mobile `360×640`, Light Mode*
- **Purpose:** Ultra-fast, offline-first alert trigger for **repeat `Rakshak` volunteers, QR-onboarded dhaba owners, and `108` EMTs** (`<6 seconds`, `<50 KB` gzipped). **Not** forced onto first-time 2G bystanders (`F-01` handles them via missed call / IVR / SMS).
- **ASCII Wireframe (`360×640`):**
```text
+----------------------------------+
| RAHAT-SETU  [●OFFLINE] [ଓଡ଼ିଆ|EN] |
| DIGIPIN: 2M2-KC6-K2TM  (±12m)    |
+----------------------------------+
|  Tap what you see (no diag!):    |
| +--------------+---------------+ |
| |   [BIKE SVG] |  [NO-HLM SVG] | |
| |  ବାଇକ୍/ଦୁର୍ଘଟଣା |  ହେଲମେଟ ନାହିଁ   | |
| |   2W (M2) ✓  |  NoHlm (H0) ✓ | |
| +--------------+---------------+ |
| +--------------+---------------+ |
| |  [DROP SVG]  |  [PRONE SVG]  | |
| |  ଅଧିକ ରକ୍ତସ୍ରାବ |   ଅଚେତ ଅଛନ୍ତି   | |
| |  Bleed (B1)  |  Unresp (U1)  | |
| +--------------+---------------+ |
|   [ 🎤 Odia Voice (Online Opt) ] |
|   *Auto-skips if noisy/offline*  |
+----------------------------------+
|  [  🚨 SEND 108 ALERT (SMS)   ]  |
|  38B SMS ready · PIN kept safe   |
+----------------------------------+
```
- **States:**
  - *GPS Acquiring:* `Finding spot...` (allows manual nearest landmark dropdown if >5s).
  - *Offline:* amber badge `OFFLINE`, CTA switches automatically to **`SEND 108 ALERT (SMS)`** launching native `sms:` URI with `38 B` `2G-TXT` frame; queues copy in IndexedDB.
  - *Voice Timeout (`>3s`):* toast `Voice skipped — tap icons above` (`asr.fallback_triggered`).
  - *Success:* full-screen confirmation card showing **`PIN: 849217`** *(keep secret!)*, `DIGIPIN: 2M2-KC6-K2TM`, and Odia s.134A assurance line.
- **Analytics Events:** `pwa.offline_queued`, `asr.fallback_triggered`, `incident.committed`.

---

## Companion Non-Screen Card — 2G Missed-Call / Odia IVR Flow (`F-01`)
```text
[P-01 Missed Call] -> [Callback within 10s, Odia Voice]
  "ନମସ୍କାର! ଏହା ରାହତ-ସେତୁ। ଆପଣଙ୍କ ନମ୍ବର ସୁରକ୍ଷିତ (ଧାରା 134A)।"
  -> Press 1: Bike/Head (M2/H0) | Press 2: Heavy Bleed (B1) | Press 3: Unconscious (U1)
  -> Confirm Landmark (Cell-Sector -> DIGIPIN 2M2-KC6-K2TM)
  -> Voice + SMS Receipt: "PIN 849217. Help coming. Keep secret for Rah-Veer." (GW strips PIN!)
```
*(No app, no smartphone, no Aadhaar at the crash scene!)*
