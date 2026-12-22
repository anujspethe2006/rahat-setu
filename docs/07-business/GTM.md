# GTM — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [BUSINESS_MODEL](BUSINESS_MODEL.md) · [PROCUREMENT](PROCUREMENT.md) · [FINANCIALS](FINANCIALS.md) · [ROADMAP](../01-product/ROADMAP.md) · [PERSONAS](../01-product/PERSONAS.md)

---

## 1. Beachhead Strategy (Smallest Viable High-Severity Market)

**Why Odisha First — and Specifically Two Contrasting Districts:**
1. **Sundargarh (`NH-143` / `SH-10` — Rural / Mining Corridor):** MoRTH top-100 #84; `902` crashes / `521` deaths / `701` injuries (2024 Dept/police); cumulative `2023–25` = `1,515` deaths (#1 in Odisha per Dept data; *reconcile 2025 Assembly reply `622/394` with CDMO/`eDAR` on Day 1*). Long distances between CHCs and tertiary CT (`Lahunipara → Rourkela ~54 km`) make the **10 Dec 2026 `108` transfer ban** acutely lethal.
2. **Khordha (`NH-16` — Urban / High-Density Corridor):** `954` crashes / `276` deaths (2025); `910` / `265` (Jan–Aug 2026). Tests multi-hospital load-balancing, private `GJAY` `Arogya Mitra` throughput, and rapid `eDAR` police volume right beside Bhubaneswar's policy decision-makers and **IIT Bhubaneswar**.

*Paired pilot advantage:* Proves both **sparse mining/rural** AND **dense urban/NH** corridors in 90 days before asking Odisha to expand to all 30 districts!

---

## 2. 90-Day Pilot Plan (`Sundargarh` + `Khordha`)

```mermaid
flowchart LR
    D0["Days 1–15: Align & Seed<br/>CDMO/eDAR data reconcile<br/>20–25 hosp verified + DLT PE<br/>Shadow-mode install"] --> D15["Days 16–45: Shadow Mode<br/>Parallel ETDC logging (zero override)<br/>Train 40 PMAM + 25 PS + 300 Rakshak<br/>200 dhaba QR kits"]
    D15 --> D45["Days 46–75: Controlled Live<br/>1-tap ACK + T-6h SI SMS nudge<br/>2s EMT drop-off check<br/>Weekly DRSC audit"]
    D45 --> D75["Days 76–90: Eval & Scale Gate<br/>Independent IIT BBS / CoERS review<br/>Verify trap-rate, ACK & eDAR SLAs<br/>Proposal → 30-district Go/No-Go"]
```

| Phase | Concrete Milestones | Exit Gate (Go/No-Go) |
|---|---|---|
| **Days 1–15 (Setup)** | Sign MoU/LoI with Commerce & Transport + NHM/SHAS + SP Sundargarh/Khordha; reconcile `2025` Sundargarh stats (`622/394` vs `eDAR`); register `TRAI DLT` PE (`₹5,900` incl. GST) + Odia SMS/IVR templates; physical verification of `20–25` hospitals (`CT`, ICU, blood bank, `GJAY`, `Arogya Mitra` shifts). | `100%` of pilot hospitals physically verified (replaces `SIMULATED_SEED` tags); `CDSCO` legal note signed. |
| **Days 16–45 (Shadow)** | Run `RAHAT-SETU` *silently beside* `108` CAD (`log-only` comparison, zero dispatch hijack); train **`40` hospital desks**, **`25` Police Stations**, **`300` `Project Rakshak` volunteers**; place missed-call / QR posters at **200 NH-143 & NH-16 dhabas, fuel pumps & toll plazas**. | `≥85%` `PMAM` desk shift-pulse uptime; `≥200` shadow incidents scored with zero `API` crashes. |
| **Days 46–75 (Live Ops)** | Enable live `ACK` (`90s` web / `180s` SMS), `T-6h` SI `SL` SMS nudges, 2s EMT drop-off flags (`F-10`), and family Odia care-location SMS (`F-15`). Weekly joint review with `CDMO`, `108` District Lead & SP. | `≥90%` `ACK` within `180s`; zero unresolved `CT:DOWN` turn-aways; zero `s.134A` complaints. |
| **Days 76–90 (Audit)** | Publish independent pilot audit (CoERS / IIT BBS): actual first-drop CT-ready %, median minutes saved vs shadow baseline, `eDAR` `<24h/48h` completion %, actual `₹/district` burn, Rule 02 failure incidents. | Present **30-district Odisha rollout** cabinet note (`₹50.45L/yr` direct cost / `₹67.5L/yr` SLA contract). |

---

## 3. Non-Coercive 7-Actor Incentive Table

*Design rule: No system survives in rural India by forcing tired staff with threats alone. Every actor gets a tangible **WIIFM ("What's In It For Me")** aligned with zero extra cognitive load.*

| # | Actor | Today's Pain / Friction | Non-Coercive `RAHAT-SETU` Incentive (WIIFM) | Backstop Guardrail |
|---:|---|---|---|---|
| **1** | **Bystander (`P-01`: Dhaba / Trucker / Citizen)** | Fears police summons, hospital bills, lost wages; 2G phone only | **Zero app + `s.134A` anonymity + anti-hijack `₹25,000 Rah-Veer` claim receipt** safe in their own hands (`F-04`) | `msisdn_hmac` `5/yr` cap + DEC quorum prevents fraudsters crowding out real helpers |
| **2** | **Victim & Family (`P-02`)** | Panic hospital-hopping, surprise cash deposits, zero location news | **Cashless `PM-RAHAT` (`₹1.5L/7d`), zero biometric gate delay (`F-07`), Odia SMS naming exact hospital (`F-15`)** | Transparent CGRMS `14555` escalation path if turned away |
| **3** | **`108` EMRI Paramedic (`P-03`)** | Blind arrivals, angry clinic gates, stuck waiting on disallowed 2nd transfers | **Single unambiguous CT-ready destination + pre-accepted ER bay** — saves EMT turnaround time & confrontation (`F-05`) | 2-second drop-off verify (`F-10`) gives EMT voice without paperwork |
| **4** | **`Arogya Mitra` PMAM Desk (`P-04`)** | Manual typing into `TMS 2.0`, surprise ambulance arrivals, chasing delayed police claims | **Already-paid role; pre-filled `TMS 2.0` intake draft (`F-08`) + 60m lead time + automated `eDAR` nudges that get their hospital paid faster!** | `90s`/`180s` timeout auto-cascades to Backup #2; zero punishment for genuine full ICU |
| **5** | **ER Trauma Physician (`P-05`)** | Zero warning before bloodied polytrauma rolls through doors | **Clean 1-line non-diagnostic notice (`M2, H0, B1, U1`) 20–60m early** — airway/CT/blood ready, better patient outcomes | Zero added EHR clicks for doctors (`PMAM` owns desk UI) |
| **6** | **Private `GJAY` Hospital Owner / Mgmt** | Fear of unpaid trauma stabilization if police miss `24h/48h` `eDAR` stamp | **Higher claim-approval certainty on `₹1.5L` `PM-RAHAT` cases** via `T-6h` police SLA nudges + fair load-balancing across peers | Monthly NHM `CT:DOWN` uptime audit deters bad-faith cherry-picking (`R-03`) |
| **7** | **Local Police SI (`P-06`: `eDAR` Officer)** | Missing geo/MLC details, late-night calls, backlog across 20 statutes | **Pre-filled `eDAR` row (`DIGIPIN`, `TMS 2.0`, timestamp) cuts verification to ~2 min** + gentle `T-6h` SMS prevents missed SLA escalations | District SP SLA dashboard surfaces chronic overdue stations cleanly |

---

## 4. First 10 → 100 → 10,000 Users & Distribution Channels (Gary Vee Bharat Playbook)

| Milestone | Who & Where | Distribution Action |
|---|---|---|
| **First 10** | 1 `108` district hub, 3 `NH-143` + 2 `NH-16` hospitals (`Arogya Mitra` leads), 4 PS `eDAR` SIs | Founder-led in-person walkthroughs inside Lahunipara/Rourkela & Khordha/Bhubaneswar desks — watch every tap with a stopwatch. |
| **First 100** | 40 hospital desks, 25 PS stations, 35 `108` EMT crew leads & RTO/DRSC champions | Short 60s **Odia training reels** shared directly inside existing `108` EMT, `PMAM`, and Odisha Police WhatsApp ops groups (no classroom deck bloat!). |
| **First 10,000** | Highway **dhabas, tea stalls, fuel pumps, mining weighbridges, toll plazas** + `Project Rakshak` (`30k` target) & `Bipad Bandhu` cohorts | **200 laminated weatherproof highway QR + big-font missed-call boards** along `NH-143` & `NH-16`! **Viral trust engine:** produce **30-second real Odia WhatsApp Status clips** showing *one verified local `₹25,000 Rah-Veer` payout* with the helper's consent — word-of-mouth spreads faster across truckers and dhaba owners than any ₹50L billboard campaign! |

### Messaging Per Audience (Zero Jargon!)
- **Dhabas / Truckers (Odia):** *"Just give a missed call — no police harassment (`s.134A`), save a life, keep a safe `₹25,000` proof code."*
- **`108` EMTs:** *"One green hospital that already said YES — no more locked CHC gates."*
- **`Arogya Mitra` / Private Hospitals:** *"Pre-filled `TMS 2.0` + police clock reminder — faster `₹1.5L` cashless approval."*
- **IAS / Police Officers:** *"Zero new headcount, `₹1.68L`/district, live `24h/48h eDAR` compliance & CT-gap proof."*

---

## 5. Strategic Partnerships

| Partner | Role in Pilot & Scale | Activation Trigger |
|---|---|---|
| **Commerce & Transport Dept, Odisha** *(Principal Sec. **Shri N.B.S. Rajput, IAS**)* | Executive sponsor, State Road Safety Fund pilot sanction, DRSC directive | Post-summit briefing (**Jan 2027**) via **23 Dec 2024 MoU** channel |
| **NHM / SHAS Odisha (`108` EMRI + `GJAY`)** | Authorizes `108` CAD shadow hook, `Arogya Mitra` desk SOP circular, monthly `CT:DOWN` audit | Joint Transport–Health letter |
| **Odisha Police (`SCRB` / `eDAR` cell)** | District SI onboarding (`F-09`) & `Bipad Bandhu` Phase-2 link (`F-17`) | SP Sundargarh + SP Khordha pilot order |
| **CoERS (IIT Madras) & IIT Bhubaneswar** | Protocol validation, independent 90-day pilot evaluation, Odia ASR eval | Hackathon felicitation (**9 Jan 2027**) |
| **IRCS / GIZ / ASDC (`Project Rakshak`)** | Distribution to existing `30,000`-target trained highway volunteers | Embed `<50 KB` PWA QR card in Rakshak refresher camps |
| **MCL (Mahanadi Coalfields Ltd) & Highway CSR** | Pilot funding (`₹3.56L`–`₹8L`) for mining-belt dhabas, signage & kits | Title-partner pitch at **PanIIT Odisha Summit (9 Jan 2027)** |

---

## 6. Post-Hackathon Launch Timeline (Hackathon → State Scale)

1. **9 Jan 2027 (PanIIT Odisha Summit):** Pitch pilot card to MCL + Commerce & Transport Dept + IIT BBS.
2. **Feb 2027:** Secure pilot sanction / CSR LOI + file Startup India Seed Fund / MeitY Startup Hub applications + initiate `CDSCO` legal opinion & `TRAI DLT` registration.
3. **Mar–May 2027:** Execute **90-day Sundargarh + Khordha pilot** (aligning privacy docs with **`DPDP` Phase 3 on 13 May 2027**!).
4. **Jun–Jul 2027:** Publish independent pilot audit; submit **GeM / GFR 2017** commercial proposal for 30-district Odisha rollout (`PROCUREMENT.md`).
