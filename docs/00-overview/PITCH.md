# PITCH — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [PROJECT_BRIEF](PROJECT_BRIEF.md) · [VISION](VISION.md) · [HACKATHON_PLAN](HACKATHON_PLAN.md) · [FINANCIALS](../07-business/FINANCIALS.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

> **CoERS Rule Check:** Pitch deck **MUST open with Novelty first** (`≤10 slides`, `<50 MB`, PDF/PPTX). Demo video is **`≤2:00`** (`20s` real problem · `70s` working software · `30s` impact & next steps) and every frame runs directly from the submitted repo (`Rule 03`).

---

## 1. The 30-Second Explanation (Alex Karp Moral & Structural Hook)

> *"India already wrote the cheques — `₹1.5 lakh` cashless care under `PM-RAHAT`, `₹25,000` for `Rah-Veer` helpers, `866` Odisha `108` ambulances, `789` GJAY private hospitals, and 24×7 `Arogya Mitra` desks. Yet Odisha's crash lethality just hit `50.7` deaths per hundred accidents — `38%` deadlier than India — because on **10 December 2026**, Odisha banned `108` from doing secondary transfers out of empanelled clinics, while dispatch still lacks a live CT-capability wire. **`RAHAT-SETU` is that missing wire**: any 2G phone pings in under 40 bytes, our router skips CT-less traps, an existing `Arogya Mitra` accepts in 90 seconds, police get a live `24h/48h eDAR` clock, and helpers keep an anti-hijack `SHA-256` receipt — all for **`₹1.68 lakh` per district per year**."*

---

## 2. The 3-Minute Final Pitch Script (Jobs Structure: Villain → Hero → Demo → "One More Thing")

*(Target pace: ~135 words/min = ~400 words total; rehearse with timer on **28 Dec–early Jan 2027** final online pitch. Assigned speakers: **Rishabh** [Hook/Tech/Close], **Anuj** [Live Demo], **Suraj** [Sim/Failures/Economics].)*

### `[0:00–0:35]` ACT 1 — The Villain (Rishabh)
- *"Two weeks ago, MoRTH released India's 2025 crash data: **1,84,769** dead — and **Odisha hit 6,483 dead, severity 50.7**, thirty-eight percent deadlier than the national average. Today, **23 December 2026**, is the second anniversary of the Odisha–IIT Madras road-safety MoU."*
- *"Here is the villain nobody's app talks about: it is **not** lack of law or lack of money. India passed `PM-RAHAT` cashless care on 13 February 2026, `Rah-Veer` ₹25,000 on 21 April 2025, and on **10 December 2026** Odisha opened ~789 private GJAY hospitals to crash victims — **and banned `108` from doing secondary transfers**. So when a blind GPS sends an unconscious biker on NH-143 to a CT-less CHC six minutes away, he enters the **67.7% referral trap**. He dies waiting for a second ambulance, a police `eDAR` stamp, or a fearful bystander."*

### `[0:35–1:00]` ACT 2 — The Hero & Novelty First (Rishabh)
- *"Existing systems each solve one slice — `108` CAD is static, `TAEI` works brilliantly in Tamil Nadu without Odisha's transfer-ban or `24h/48h eDAR` clock, and GoodSAM needs a 4G smartphone. **Meet `RAHAT-SETU v2.1`** — no hospital door stays closed in the Golden Hour. Zero citizen hardware, zero new ER-nurse clicks, zero diagnostic AI outside `CDSCO`'s July 2026 non-MDSW safe harbour."*

### `[1:00–2:10]` ACT 3 — The Live Demo (Anuj — screen share running offline!)
- *"`23:10 IST`, Lahunipara, NH-143. A dhaba owner on a 2G keypad sends one missed call — or taps 4 icons on a pre-cached `<50 KB` `Rakshak` PWA. Watch: **80-byte GSM-7 frame**, real **`DIGIPIN 2M2-KC6-K2TM`**, zero Aadhaar, zero plaintext phone number — only a peppered `SHA-256` commitment."*
- *"Now the **Split-Screen Dispatch Race**. Blind nearest picks CHC Lahunipara — 6 minutes away, **no CT** — locked into a `+115 min` transfer trap: **146 minutes** total *(illustrative)*. `RAHAT-SETU` skips it and hits **JP Hospital Rourkela** — 128-slice CT, GJAY, ACKed — **81 minutes** total. **65 minutes saved before the ambulance even turns left.**"*
- *"At JP Hospital's **already-paid 24×7 `Arogya Mitra` desk**, Sunita clicks `ACCEPT` — zero nurse workload. Our backend exports a schema-validated **`FHIR R4` + `eDAR` + `TMS 2.0`** draft and starts the **`48:00:00` police authentication clock**."*
- *"Watch Bruce Schneier's test: an attacker copies the pre-arrival hash to hijack Ramesh's `₹25,000 Rah-Veer` reward → **`REJECTED`**. Sixth PIN guess → **`LOCKED`**. True PIN at the ER desk → **`VERIFIED` once**."*

### `[2:10–2:40]` ACT 4 — Evidence, Honesty & Economics (Suraj)
- *"We ran a seeded **`N=1,000` discrete-event Monte Carlo** — AND per **Rule 02**, we published every way this fails: 2 AM stale hospital pings (swept at `0/20/40%`), monsoon speed drops (`-20/-40%`), zero-bar forest ghats, noisy Odia ASR (`~15–45%` WER → 4-tap fallback), gate refusals logged to SHAS/`14555`, and staged fraud needing 3-party DEC quorum."*
- *"Bottom-up verified cost with 18% GST: **`₹3.56 lakh`/year** for a 1-district pilot, **`₹50.45 lakh`/year** across all 30 Odisha districts — **`₹1.68 lakh` per district**. That is **0.105%** of EMAS Phase-II's annual budget. One Odisha `108` ambulance buys **15.4 district-years** of this wire. Break-even? **0.55 lives per year** — 0.0085% of Odisha's toll."*

### `[2:40–3:00]` ACT 5 — "One More Thing" (Rishabh)
- *"One more thing: every `CT:DOWN` decline is hash-chained. Within 90 days of a **Sundargarh + Khordha** pilot with Commerce & Transport, NHM/SHAS, and Odisha Police, the state doesn't just route around missing CT scanners — **it finally knows exactly which highway district deserves the next CT scanner.** Team Savyasachi. Our repo runs offline in 60 seconds. Thank you."*

---

## 3. Exact 2:00 Demo Video Shot List (`20s / 70s / 30s` — CoERS Rubric `10%`)

| Time | Duration | Visual on Screen | Spoken VO / Captions | Repo Command / View |
|---|---|---|---|---|
| `0:00–0:08` | 8s | Dark-navy (`#071030`) NH-143 Lahunipara pin at `23:10 IST`; crisp caption: *2W vs tipper · patchy 2G · Odisha severity `50.7` (+38.1% vs India)* | "NH-143, 11:10 PM. Odisha's crash lethality is 50.7 — 38% deadlier than India." | Deck Slide 3 / static map card |
| `0:08–0:20` | 12s | Flash 3 policy badges: `PM-RAHAT ₹1.5L (13 Feb 2026)` · `67.7% referral trap` · **`10 Dec 2026: 108 2nd-xfer BANNED`** | "Laws exist. Yet on 10 December 2026 Odisha banned 108 secondary transfers — turning nearest CT-less clinics into traps." | Motion overlay graphic |
| `0:20–0:35` | 15s | **View 1 (`apps/field-pwa`):** Tap 4 icons (`2W`, `Bleed`, `Unconscious`, `2G SMS`). Highlight `80B` `CR` frame, `38B` `2G-TXT`, real **`DIGIPIN 2M2-KC6-K2TM`**, `p24` hash | "One missed call or 4 taps: 80-byte GSM-7 packet, India Post DIGIPIN, zero Aadhaar, SHA-256 commitment." | `POST /v2/incidents/commit` (`API-01`), `POST /v2/sms/inbound` (`API-02`) |
| `0:35–0:55` | 20s | **View 2 (Split-Screen Dispatch Race):** Left = *Blind Nearest* (`CHC Lahunipara`, 6m → **`+115m` trap = `146m`**). Right = **`RAHAT-SETU ETDC`** (`JP Hospital Rourkela`, CT/GJAY/ACK = **`81m`**, `-65m` badge, clearly labeled *illustrative model*) | "Blind GPS locks into a 146-minute transfer trap. RAHAT-SETU skips the CT-less CHC and locks JP Hospital — 65 minutes saved." | `POST /v2/routing/etdc` (`API-03`) |
| `0:55–1:12` | 17s | **View 3 (`Arogya Mitra` Desk + `View 4` SI Console):** Click `ACCEPT` (`90s` timer stops) → JSON drawer displays **`FHIR R4` + `eDAR` + `TMS 2.0`** IDs → `48:00:00` countdown ticks + `T-6h` alert preview | "Existing 24×7 Arogya Mitra accepts in 1 tap — zero nurse clicks. Pre-filled FHIR R4, eDAR, TMS 2.0, and live 48-hour police SLA." | `API-04`, `API-09`, `API-08` |
| `1:12–1:30` | 18s | **Attack-Demo Drawer (`F-04`):** (1) Paste copied hash → red **`REJECTED (Hijack)`**; (2) Submit 6th wrong PIN → **`LOCKED`**; (3) Real PIN `849217` (fresh case) → green **`VERIFIED` + `audit_events` chain OK** | "Copied hash to steal the ₹25,000 Rah-Veer reward? Rejected. Sixth guess? Locked. True PIN at ER? Verified once." | `API-06`, `API-10` |
| `1:30–1:46` | 16s | **CLI Charts (`sim_benchmark.py`):** Show `N=1,000` Monte Carlo PNG + **Rule 02 Failure Table** (`0/20/40%` stale sweep, `-20/-40%` rain, zero-bar limit, Odia ASR fallback) | "Across 1,000 simulated crashes — and honestly tested at 40% stale pings and monsoon slowdowns — trap rate collapses." | `python -m services.sim.sim_benchmark` |
| `1:46–2:00` | 14s | Cost bar (`₹3.56L/dist pilot` · `₹50.45L/30-dist = 0.105% EMAS Ph-II` · **`0.55 lives/yr` break-even**) + **Team Savyasachi** + repo QR + `OD-SNG` pilot callout | "₹1.68 lakh per district per year. Break-even: 0.55 lives across Odisha. Repo runs offline in 60 seconds." | Deck Slide 8 / Slide 10 |

*(Production check: 1920×1080 30fps MP4, H.264, `<150 MB`, burnt-in crisp English captions, readable on both phone portrait and laptop!)*

---

## 4. ≤10-Slide Pitch Deck Outline (**Novelty First!** — CoERS Official Order)

*Visual theme: CoERS DNA — Deep Navy (`#071030`/`#1E3A8A`), Safety Amber (`#F59E0B`), Cyan (`#06B6D4`), Light Canvas (`#F8FAFC`), `Bahnschrift` headings, `Segoe UI` body, `Consolas` hashes/`DIGIPIN`. Export: `.pdf` + `.pptx`, `<50 MB`.*

| Slide | Title (Action Headline) | Core Visual & Key Numbers | Rubric Weight Hit |
|---:|---|---|---|
| **1** | **RAHAT-SETU v2.1** — *No Hospital Door Stays Closed in the Golden Hour* | Hero strip · Theme 03 · Team Savyasachi (Rishabh, Suraj, Anuj) · **23 Dec 2024 Odisha–IITM MoU 2nd Anniversary** hook | Framing |
| **2** | **Novelty First:** *The Missing Wire Between India's Emergency Laws* | **6-capability Comparison Matrix** vs `108` static CAD · `TAEI` + `iRAD`/`TARA` · `RED.Health`/`Medulance` · `GoodSAM` · Generic SMS apps (shows Dec 2026 transfer-ban guardrail, `24h/48h` SLA, 2G Commit-Reveal, PMAM desk, non-MDSW, `CT:DOWN` audit!) | **Novelty (`10%`)** |
| **3** | **Why Now (Dec 2026):** *5 Live Evidence Points, 1 Lethal Gap* | MoRTH 2025 (`1,84,769` / `36.7`) vs **Odisha `6,483` / `50.7` (+38.1%)** · `67.7%` referral rate · `13 Feb 2026 PM-RAHAT` · `10 Dec 2026 108 SOP` · `21 Apr 2025 Rah-Veer` · `Sundargarh` + `Khordha` corridor mini-map | **Problem & Evidence (`10%`)** |
| **4** | **Solution & Architecture:** *2G Keypad to Pre-Filled `eDAR` in One Wire* | Clean horizontal flow diagram (`F-01..F-15`): 2G/`<50 KB` PWA → Gateway (strips PIN, adds `K_srv`) → FastAPI `ETDC` (`M-01`) → `Arogya Mitra` 1-tap (`90s`/`180s`) → `FHIR R4`/`eDAR`/`TMS 2.0` + `48h` SI clock + `audit_events` chain | **Tech Soundness (`10%`)** |
| **5** | **Technical & Legal Rigor:** *Crypto That Holds Up + Zero-MDSW Safety* | 5 GSM-7 byte counts (`80/38/32/65/62B`) · `Mode A` pepper `K_srv` + `Mode B` salt + `5/yr` cap (`E-05`) · Verified `DIGIPIN` (`39J-49L-L8T4` / `2M2-KC6-K2TM`) · **`CDSCO/MD/GD/MDSW/01/2026`** non-diagnostic boundary · **`DPDP s.7(f)`** + Ph3 `13 May 2027` | **Tech (`10%`) + Legal** |
| **6** | **Stage & Simulated PoC Results:** *Real Repo, `N=1,000` Monte Carlo* | 2×2 screenshot grid of working app (Field PWA, Split-Screen Race `81m vs 146m` illustrative, PMAM Desk, SI Clock) + Matplotlib PNG chart with **95% CIs** & exact `SIMULATED_SEED` disclosure label | **PoC (`20%`) + Impact (`25%`)** |
| **7** | **Rule 02 Honest Failure Modes & Mitigations** | 6-row table: Stale 2 AM CT (`0/20/40%` sweep) · Zero-bar forest dead zone · Noisy Odia ASR (`~15–45%` WER → 4-tap `<6s`) · Monsoon speed (`-20/-40%`) · Gate refusal (`14555` audit) · Collusive fake crash (3-party DEC quorum) | **Rule 02 + Impact (`25%`)** |
| **8** | **Feasibility, Pilot & Cost:** *90-Day Sundargarh + Khordha Plan* | Named deployers (**Shri N.B.S. Rajput, IAS**, Commerce & Transport + NHM/SHAS + Odisha Police) · 5-line bottom-up cost table (`₹3.56L` pilot / `₹50.45L` 30-dist = **`₹1.68L/dist/yr`**) · `0.55 lives/yr` break-even · `0.105%` EMAS Ph-II · `7.29×` / `15.42×` vs 1 ambulance | **Feasibility (`10%`) + Cost (`5%`)** |
| **9** | **Scale & Ecosystem Impact:** *36 States, BIMSTEC, & Infra Intelligence* | Repeatable DPI adapter (`ERSS 112`, `eDAR`, `ABDM`, `TMS 2.0`) · Odisha → High-severity NH/SH states → BIMSTEC · `CT:DOWN` turn-away heatmaps guide next hospital capex · SDG 3.6 & 11.2 | **Scalability (`5%`) + Impact (`25%`)** |
| **10** | **Team, Repo QR & V2 Roadmap** | **Team Savyasachi** ownership split · QR/links to Repo ZIP, Video, `MAP.md` · Phase-2 roadmap: `F-16 NAADI-108`, `F-17 Bipad Bandhu + Rakshak`, `F-18 BIPAD-MESH` LoRa dead-zone milepost · *"Ready to deploy Monday morning."* | **Trust + Close** |

---

## 5. Live Demo Script (Exact Clicks + Offline Fallback Plan)

### Pre-Flight (T-10 min before final online pitch)
1. Terminal 1: `cd s:\Road-Safety\rahat-setu && .venv\Scripts\uvicorn services.api.app.main:app --port 8000`
2. Terminal 2: `cd apps/web && npm run dev -- --port 5173` *(plus `field-pwa` tab on `localhost:5174` or `/pwa` route)*
3. Browser check: `http://localhost:8000/v2/health` shows `{"status":"ok","mdsw_boundary":"logistics_only"}`. Disable Wi-Fi briefly during rehearsal to confirm MapLibre loads cached local corridor GeoJSON (`Rule 03`!).

### Exact Click Sequence (Matches `[1:00–2:10]` Above)
1. **Tab 1 — Field Trigger:** Click `Scenario: NH-143 Lahunipara (23:10)` → tap `2W / Head`, `Severe Bleed`, `Unconscious` → click `Generate 2G Packet` → point at `80B` `CR` frame, `38B` `2G-TXT`, `2M2-KC6-K2TM`, `p24` hash, zero plaintext MSISDN.
2. **Tab 2 — Dispatch Race:** Click `Run Dispatch Race` → wait 3s animation → point left (`CHC Lahunipara`, `146m`, red badge `SKIPPED: No CT · Dec 10 Xfer Ban`) → point right (`JP Hospital Rourkela`, `81m`, green badge `ACKED · 128-slice CT`). Toggle `Stale 40%` slider briefly if asked.
3. **Tab 3 — `Arogya Mitra` Desk:** Confirm `CT:Y`, `ICU:4` → click `ACCEPT (90s SLA)` → click `Inspect FHIR R4 / eDAR / TMS 2.0 JSON` → switch to **Tab 4 (Police SI SLA)** → point at `48:00:00` red clock + `T-6h` SMS frame (`62B` `SL`).
4. **Attack-Demo Drawer:** Click `1. Replay Copied Hash` → red `403 HIJACK_REJECTED` → click `2. 6th PIN Guess` → red `423 LOCKED` → click `3. Valid Reveal (849217)` → green `200 REVEALED` → click `Verify Audit Chain` → `seq_id 1..N VALID`.

### Offline / Crash Fallback Plan
| Failure | Instant Fallback (≤3s switch) |
|---|---|
| Live Wi-Fi / Zoom screen stutter | Localhost stack runs **100% offline** — zero cloud dependency; keep local GeoJSON tiles cached. |
| Port conflict / backend crash mid-demo | Pre-recorded backup MP4 of the exact 70s clickthrough queued in VLC (`Spacebar` ready) + pre-exported `demo_snapshots/` PNGs on Desktop. |
| MapLibre WebGL glitch in screen share | Built-in SVG corridor schematic toggle (`NH-143`: Lahunipara → RGH → JP Hospital) embedded directly in View 2. |

---

## 6. Tough Judge Q&A Bank (28 Questions Across 7 Judge Archetypes)

*(Practice crisp ≤25-second answers. Never dodge a weakness — cite the exact mitigation or `SIMULATED_SEED` tag.)*

### A. Prof. Venkatesh Balasubramanian / CoERS & `TAEI` Lens (4 Qs)
1. **Q: Tamil Nadu's `TAEI` and CoERS's `iRAD`/`TARA` already do trauma-centre mapping and pre-alert. Why isn't this redundant?**  
   **A:** *"We explicitly cite `TAEI` and `iRAD`/`TARA` as the proven foundation (`PROJECT_BRIEF` §1). `TAEI` runs in Tamil Nadu; Odisha has none — and neither `TAEI` nor `iRAD` currently enforces Odisha's **10 Dec 2026 `108` secondary-transfer ban**, tracks `PM-RAHAT`'s **`24h/48h eDAR` police SLA**, provides **2G keypad `SHA-256` commit-reveal `Rah-Veer`**, or logs private-hospital `CT:DOWN` turn-aways into a monthly GJAY audit."*
2. **Q: Your `ETDC` router (`M-01`) uses deterministic heuristics instead of deep learning. Isn't that low-tech?**  
   **A:** *"It's deliberate engineering — two reasons. First, deterministic clinician-tunable weights (`T_drive + T_queue + T_2nd_xfer + T_admin`) are auditable by a District Trauma Committee and never hallucinate a hospital skip. Second, it keeps `RAHAT-SETU` strictly outside `CDSCO/MD/GD/MDSW/01/2026` licensing so a pilot can start in 90 days instead of waiting 18 months for SaMD certification."*
3. **Q: How does `RAHAT-SETU` avoid duplicating `Sanjaya` or `RATH` analytics?**  
   **A:** *"We feed them rather than compete with them. Our `E-06` `paramedic_verifications` (actual `CT` uptime and turn-aways) and `E-07` `edar_packets` (`DIGIPIN`, `TMS 2.0`, `eDAR` timestamps) export clean structured JSON that enriches `Sanjaya`'s spatial analytics with post-crash supply-gap ground truth."*
4. **Q: Your hackathon maps and road distances — are those real Odisha hospitals or invented?**  
   **A:** *"Coordinates and facility names come from public OSM Overpass + SHAS/PM-JAY listings for Sundargarh and Khordha. Live bed counts, CT queue lengths, and `ETDC` timing parameters are **explicitly tagged `SIMULATED_SEED`** (`R-09`). Zero fabricated live hospital claims."*

### B. Shri N.B.S. Rajput, IAS (1999) / Odisha Commerce & Transport + NHM Buyer Lens (4 Qs)
5. **Q: We just deployed `866` `108` ambulances and `24×7` `Arogya Mitra` desks. Why should I approve another dashboard that staff ignore by week 6?**  
   **A:** *"Zero new roles, zero ER-nurse clicks, and no extra app for citizens. It binds to the **already-funded `Arogya Mitra` desk**, adds one `ACCEPT`/`DECLINE` chime with a `90s` web / `180s` SMS fallback, and only asks 1 tap per shift to pulse `CT` status. Missing the 4h pulse simply triggers a 10s voice check before skipping — it degrades gracefully instead of breaking dispatch."*
6. **Q: Can this run inside Odisha's government IT / GeM procurement rules without vendor lock-in?**  
   **A:** *"Yes — Apache 2.0/MIT/BSD core, `₹3.56L` pilot sits well inside GFR 2017 direct/limited-tender thresholds, full India residency (`ap-south-1` or **NIC MeghRaj**), and open `FHIR R4` + `eDAR` export means the state owns 100% of its data and schema (`PROCUREMENT.md`)."*
7. **Q: Private hospitals might just mark `CT:DOWN` at 2 AM to avoid uninsured or messy MLC crash victims. How do you stop that?**  
   **A:** *"Software can't force a locked door — we disclose that under `Rule 02` (`R-03`, `R-07`). What it *does* do is record every `DECLINE` and paramedic `turned_away` tap (`E-06`) in a tamper-evident hash chain (`E-04`), giving SHAS/NHM objective monthly `CT:DOWN` uptime audits tied to GJAY empanelment and CGRMS `14555` escalation."*
8. **Q: Which Odisha district number do you cite for Sundargarh — 2024 Dept's `521` deaths or the 2025 Assembly reply's `394`?**  
   **A:** *"We cite both transparently and flag the reconciliation item in `PROJECT_BRIEF.md`! 2024 Dept/police recorded `902/521`; cumulative `2023–25` Dept data cites `1,515` deaths; an Assembly reply cited `622/394` for 2025 and `634/355` for Jan–Aug 2026. Reconciling dataset scope with CDMO/`eDAR` is a Day-1 pilot task before publishing any live baseline."*

### C. Trauma Surgeon (Dr. Sushma Sagar / Dr. Mathew Varghese) Lens (4 Qs)
9. **Q: What if a patient has an airway obstruction or active arterial bleed 6 km from a CHC, and your router bypasses the CHC to drive 75 minutes to Rourkela?**  
   **A:** *"Critical clinical edge case! Our **non-diagnostic** `M-01` routing weights **stabilisation-first overrides** configured by the State Trauma Committee — `108` ALS paramedics stabilise airway/haemorrhage en route, and when an explicit clinician-set `airway_imminent` flag or paramedic override is triggered, `108` stops at the nearest facility for immediate lifesaving stabilisation, logging the clinical override in `E-04` rather than silently hiding it. We never remove paramedic judgment."*
10. **Q: Isn't `75 minutes` to Rourkela already past the Golden Hour?**  
    **A:** *"Yes, and we don't hide that reality — in rural mining districts like Sundargarh, `54 km` to the nearest 24×7 CT *is* the geography. What `RAHAT-SETU` cuts is the **catastrophic `+65 min` extra delay** (6m clinic + 115m secondary private-ambulance transfer + un-pre-alerted CT queue), turning a `146m` hopeless wait into an `81m` CT-ready arrival with trauma standby primed 60m early."*
11. **Q: What data actually reaches my ER before the patient rolls in? I don't have time to read an essay.**  
    **A:** *"Exactly one terse, non-diagnostic pre-arrival logistics card: `M2 (2W/high-energy), H0 (no helmet), B1 (visible bleed flag), U1 (unresponsive flag)` + ETA + `DIGIPIN` + `TMS 2.0` temp-UUID draft. That's enough to wake CT tech, airway tray, and blood bank — zero fake diagnostic scores."*
12. **Q: Does zero-biometric admission break `PM-RAHAT` claims if the patient is an unconscious John Doe with no Aadhaar?**  
    **A:** *"No — it **aligns** with the national rollback of facial-ID gate checks on `PM-RAHAT`! We issue a `Temp-UUID` at admission (`F-07`), start cashless stabilisation immediately, and link `ABHA`/beneficiary identity asynchronously once the patient or family arrives within the `24h/48h` window."*

### D. Bruce Schneier / Security & Cryptography Lens (4 Qs)
13. **Q: A 6-digit PIN only has `10^6` combinations. Couldn't an attacker who sees `H` offline brute-force the PIN in 10 milliseconds?**  
    **A:** *"Yes — *if* `K_srv` wasn't there! That's why we explicitly split our docs: the published test vector omits `K_srv` solely so judges can reproduce `SHA-256` independently. In production `Mode A`, **`H = SHA-256(K_srv || MSISDN || geo || ts || PIN_6)`** includes a server-side HSM/KMS pepper `K_srv` that never leaves the core, PLUS `reveal_tries ≤ 5` atomic lockout (`E-01`). Offline cracking is infeasible without compromising the server pepper."*
14. **Q: In `2G-TXT` (`38B`), the bystander's SMS carries the raw PIN through the telecom SMSC. Isn't that a trust leak?**  
    **A:** *"Explicitly logged as **`R-11`**! Our DLT gateway computes the peppered `SHA-256` in RAM, strips the raw PIN immediately, and never writes it to dispatch, ER, or police DBs/logs. For high-integrity claims, the **TLS desk UI** or **`Mode B` app (`64b` client salt)** keeps the secret strictly on the caller's device."*
15. **Q: What stops a corrupt bystander + corrupt hospital clerk from staging fake crashes to farm `₹25,000 Rah-Veer` rewards?**  
    **A:** *"Commit-reveal stops **insider theft of a real helper's receipt**, NOT collusive staged crashes (`Rule 02`, `R-04`). For staged fraud, we enforce **3-party quorum** (helper reveal + ER trauma intake + police `eDAR` site check), **`msisdn_hmac` `5/yr` cap** (`E-05`), `(±500m, ±15m)` spatio-temporal dedupe, and mandatory District Evaluation Committee (DEC) review."*
16. **Q: Your `audit_events` hash chain is stored in PostgreSQL/SQLite. Couldn't a DB admin rewrite the whole chain from row 1?**  
    **A:** *"In the local SQLite MVP, yes — good catch. In production (`F-14`), daily Merkle/chain-head digests anchor externally to **AWS S3 Object Lock (WORM, `ap-south-1`, 180d `CERT-In`)** or NIC immutable storage so silent retroactive rewriting is detectable immediately."*

### E. Warren Buffett / Unit-Economics & Moat Lens (4 Qs)
17. **Q: Why can't a big IT vendor or EMRI itself copy this in two months?**  
    **A:** *"Code isn't the moat — the **cross-agency trust & operational seam** is. Stitching `108` EMRI, private `GJAY` `Arogya Mitra` desks, Odisha Police `eDAR`, and `Rah-Veer` DEC audits with historical `CT:DOWN` reliability scores creates a **compounding district-level data flywheel**. The first system with 12 months of verified hospital-readiness data owns the trust ledger."*
18. **Q: Your `₹50.45L/yr` whole-state number assumes `₹0.18` SMS and 30% training discount. What if real government procurement costs 30% more?**  
    **A:** *"We ran the **Buffett `+30%` stress test**: pilot rises from `₹3.56L` → **`₹4.62L/yr`**, state rises from `₹50.45L` → **`₹65.58L/yr` (`₹2.19L/dist/yr`)**. Break-even only moves from `0.55` to **`0.72 lives/yr`** (`0.011%` of Odisha's `6,483` deaths) — still `0.137%` of EMAS Ph-II."*
19. **Q: Who actually signs the cheque after the hackathon ends? You can't charge dying crash victims or 2G dhaba owners.**  
    **A:** *"Never charge victims or bystanders. Primary payer is **B2G** (`Commerce & Transport Dept` State Road Safety Fund / `NHM-SHAS` Odisha EMS IT line — `₹3.56L` pilot, `₹50.45L` state). Secondary bridge during pilot: **CSR** (e.g., mining/highway corporates like MCL in Sundargarh), **Startup India Seed Fund**, and **MeitY Startup Hub** grants (`FINANCIALS.md`)."*
20. **Q: Is `₹1.68L/dist/yr` missing hidden call-centre labour or hardware CapEx?**  
    **A:** *"We deliberately included `0.25 FTE` pilot / `60% FTE` state ops + `₹3L` STQC audit + `₹1,200`/desk + `₹150`/`Rakshak` kit training. What's excluded by design: existing `108` ambulances, `Arogya Mitra` salaries, and police salaries (already budgeted sunk costs!). Zero roadside hardware is bought in MVP/v1 (`BIPAD-MESH` LoRa is a separate Phase-2 budget line)."*

### F. CDSCO / DPDP Lawyer Lens (4 Qs)
21. **Q: You output `severity_tier` (`RED`/`AMBER`) and triage flags (`U1`, `B1`). Doesn't `CDSCO/MD/GD/MDSW/01/2026` classify triage software as Class B/C Medical Device Software?**  
    **A:** *"Crucial distinction! We do **not** diagnose TBI, compute shock index, predict mortality, or recommend clinical treatment. Our `RED`/`AMBER` flag mirrors `PM-RAHAT`'s **administrative `24h` vs `48h` police SLA window**, and `U1/B1` are **plain caller-reported logistical descriptors** forwarded unmodified to clinicians — explicitly outside MDR 2017 under the **21 Jul 2026** non-diagnostic logistics/admin guidance. Still, before live hospital pilot we obtain formal legal sign-off on every UI label (`R-05`)."*
22. **Q: Processing an unconscious victim's location and hospital intake without consent violates `DPDP Act 2023`, doesn't it?**  
    **A:** *"No — **`DPDP Act 2023 s.7(f)`** explicitly authorises processing personal data *without* prior consent for responding to a **medical emergency involving a threat to life or immediate threat to health**. And ahead of **Phase 3 core Data Fiduciary rules (`13 May 2027`)**, we enforce data minimisation (helper `commit_hash` excluded from `FHIR`), India-only residency (`ap-south-1` / NIC MeghRaj), and `Temp-UUID` masking."*
23. **Q: Wait — aren't you violating `MV Act s.134A` Good Samaritan anonymity if you store `msisdn_hmac`?**  
    **A:** *"Good Samaritan protection bars *compelled disclosure* of identity at the scene or harassment for summons — not optional reward claiming. Storing a keyed one-way `msisdn_hmac` prevents `>5/yr` fraud caps **without** revealing phone number, name, or Aadhaar to police or hospital staff unless the helper *voluntarily* executes `Reveal` for `₹25k Rah-Veer`."*
24. **Q: Where is `CERT-In` 6-hour incident reporting and 180-day log retention handled?**  
    **A:** *"Built into `F-14` (`E-04` `audit_events` hash-chained log retained 180 days in `ap-south-1` WORM in prod) and our `RUNBOOK.md` incident procedure triggers `CERT-In` notification within 6 hours for any security breach."*

### G. Rule 02 Sceptic / Real-World Field Reality Lens (4 Qs)
25. **Q: A first-time bystander on NH-143 at midnight has 1-bar Edge and zero patience. Can they really run a PWA?**  
    **A:** *"No — we killed that fallacy in Round 2 of our own design! First-time bystanders use **zero-app 2G missed call / Odia IVR / `38B` SMS (`F-01`)**. The `<50 KB` PWA (`F-03`) is strictly pre-installed via QR for **repeat actors**: `Project Rakshak` volunteers, toll staff, highway dhabas, and `108` crews."*
26. **Q: What happens in Koraput or Koida forest corridors where there isn't even 1 bar of 2G?**  
    **A:** *"Under `Rule 02`, we state plainly: **software cannot beat zero RF**. `sms:` queues locally until 2G returns (`R-02`). That exact gap motivates Phase-2 `F-18` (`BIPAD-MESH` 865 MHz LoRa solar mileposts) only after core connected corridors prove out."*
27. **Q: Your Bhashini Odia ASR accuracy — what happens with diesel tipper noise and Sambalpuri/western Odisha dialect?**  
    **A:** *"Published open-benchmark baselines (`IndicConformer` / IWSLT-like noisy Odia) show **`~15–45%` WER** under ambient noise — far too fragile as a primary trigger (`R-06`). So Bhashini (`M-02`) is strictly **optional online enrichment**; DTMF keys `1-2-3` on IVR and **4-tap icons (`<6s`)** carry the mission-critical path."*
28. **Q: Can you claim `RAHAT-SETU` will cut Odisha crash deaths by 30%?**  
    **A:** *"Absolutely not — and we'd distrust any hackathon team that did! Our PoC models **time-to-definitive-care delta and referral-trap elimination** (`N=1,000` simulated crashes). Converting minutes saved into clinical survival requires a live, Ethics-Committee-aligned **90-day pilot** with `eDAR` and 30-day hospital outcome tracking."*

---

## 7. Sponsor & Summit Partner Angle (PanIIT Odisha × MCL × IIT Bhubaneswar × CoERS)

| Partner | Why `RAHAT-SETU v2.1` Resonates Directly | Concrete Post-Summit Ask |
|---|---|---|
| **CoERS / RBG Labs (IIT Madras)** | Extends `iRAD`/`TARA`/`TAEI` thinking into Odisha with `PM-RAHAT` SLA + `Rule 02` rigour; marks **23 Dec 2024 MoU 2nd Anniversary** | Technical co-review of `M-01` weights & `eDAR` mapping for Sundargarh pilot |
| **Mahanadi Coalfields Ltd (MCL — Title Partner)** | Heavy coal/mining tipper corridors (**NH-143 Sundargarh / Angul / Jharsuguda**) are ground zero for 2W-vs-tipper fatalities | Sponsor **`₹3.56L`–`₹8L` CSR pilot grant** covering Sundargarh mining belt (`200` dhabas + `300` `Rakshak` kits) |
| **IIT Bhubaneswar (Institutional Partner)** | Proximal Odisha research host near **Khordha (`NH-16`)** pilot corridor | Independent **90-day pilot evaluation** & Odia dialect/noise ASR test corpus |
| **PanIIT Alumni / Govt of Odisha** | Showcases deployable, low-cost Odisha DPI built for **Shri N.B.S. Rajput, IAS**'s active mandates | Intro to **Commerce & Transport + NHM/SHAS** for 90-day Sundargarh + Khordha MoU |
