# IMPACT — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [VISION](../00-overview/VISION.md) · [METRICS](../01-product/METRICS.md) · [FINANCIALS](FINANCIALS.md) · [RISK_REGISTER](../06-security-compliance/RISK_REGISTER.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)

---

## 1. Theory of Change

```mermaid
flowchart LR
    I["Inputs (Already Funded + ₹50.45L/yr)<br/>• PM-RAHAT ₹1.5L/7d & Rah-Veer ₹25k<br/>• 866 Odisha 108 fleet & 789 GJAY desks<br/>• RAHAT-SETU wire (F-01..F-15)"] --> A["Activities<br/>• 2G missed-call/SMS + <50 KB PWA<br/>• CT/ICU-gated ETDC routing<br/>• 90s/180s PMAM ACK & T-6h eDAR nudge<br/>• Commit-Reveal receipt + CT:DOWN log"]
    A --> O["Outputs (Measurable in Pilot)<br/>• % red-tier cases routed past CT-less clinics<br/>• Median minutes saved vs shadow 108 baseline<br/>• % eDAR authenticated ≤24h/48h<br/>• Verified Rah-Veer helper claims w/o summons"]
    O --> OC["Outcomes (90d–18m)<br/>• Drop in secondary referral loop (vs 67.7%)<br/>• Higher GJAY trauma admission acceptance<br/>• Faster cashless PM-RAHAT settlement<br/>• Capex map of missing CT/blood-bank gaps"]
    OC --> IM["Long-Term Impact (2–5 yr)<br/>• Lower post-crash severity vs 50.7 baseline<br/>• Reduced out-of-pocket catastrophic debt<br/>• Higher Good Samaritan willingness on NH/SH"]
```

---

## 2. Rule 02 Honesty Statement *(Read Before Every Impact Claim!)*

> **We do NOT claim a clinical mortality reduction % in the hackathon MVP.**  
> 1. Our PoC (`F-12`) reports **simulated time-to-definitive-care (`ETDC`) delta and secondary-referral-trap elimination** across `N=1,000` seeded crashes with fixed random seeds and 95% confidence intervals — **explicitly tagged `SIMULATED_SEED`** (`R-09`).  
> 2. Converting *minutes saved* into *lives saved* depends on crash biomechanics, pre-hospital ALS care, surgeon availability, and blood supply — factors outside software alone. Only a **controlled 90-day live pilot** linked to `eDAR` and 30-day hospital outcomes can estimate real mortality change.  
> 3. **Known unmitigated limits disclosed openly:** zero-cellular forest/ghat dead zones (`R-02`), stale 2 AM hospital pings (`R-01`, swept at `0/20/40%`), noisy highway Odia ASR (`R-06`, `~15–45%` WER → 4-tap fallback), monsoon/coal-truck slowdowns (`-20/-40%` speed sweep), physical gate refusals (`R-07`, logged to `14555`), and staged collusive crash fraud (`R-04`, requires 3-party DEC quorum).

---

## 3. Impact Metrics & Measurement Plan

| Metric | Level | Definition / Formula | Baseline (Cited Source) | Pilot Target (90d) | Data Source |
|---|---|---|---|---|---|
| **First-Drop Definitive-Care Rate** | Outcome | Red-tier `108` RTA drops arriving at a CT + trauma-ready facility without inter-hospital transfer | India inter-hospital referral rate: **`67.7%`** *(PubMed cited study; verify Odisha district baseline in Days 1–15)* | `≥95%` where CT exists within corridor | `E-03`, `E-06`, `eDAR` |
| **Median `ETDC` Delay Delta** | Output | `Median(ETDC_blind − ETDC_RAHAT_SETU)` for red-tier cases | `0m` *(NH-143 worked illustrative: `146m vs 81m` = `-65m`)* | `≥15–30m` reduction in rural districts *(measure shadow baseline!)* | `E-03`, `E-10`, `108` GPS |
| **`PMAM` Desk ACK SLA** | Output | `%` of offers accepted/declined within `90s` web / `180s` SMS | No automated pre-arrival handshake today | `≥90%` within `180s` | `E-03` |
| **`PM-RAHAT` `24h/48h eDAR` SLA** | Outcome | `%` of `PM-RAHAT` admissions authenticated by police before window expiry | Manual station follow-up; risk of late Days 2–7 release | `≥90%` on-time (`T-6h` nudge active) | `E-07` |
| **`CT:DOWN` Turn-Away Transparency** | Output | `#` of logged declines/paramedic gate turn-aways audited monthly | Unlogged informal verbal refusals | `100%` hash-chained & reviewed at monthly SHAS/DRSC | `E-04`, `E-06` |
| **Helper Anonymity & Integrity** | Output | `%` `Rah-Veer` claims verified w/ zero pre-arrival PII leak & zero hijack | Paper/SMS receipt exposure (`s.134A` friction) | `100%` commit-reveal pass; `0` hijack events | `E-05`, `E-04` |
| **Post-Crash Lethality (Long-Term)** | Impact | Deaths per 100 crashes in pilot vs matched control districts | Odisha 2025: **`50.7`** (`6,483 / 12,782`); India: **`36.7`** | Evaluated at **12 months** (not claimed at Day 90!) | MoRTH / `eDAR` |

### Evaluation Design (Independent — IIT Bhubaneswar / CoERS)
- **Days 16–45 Shadow Baseline:** Measure *actual* current `108` drop destinations, door-to-CT times, and `eDAR` turnaround in Sundargarh and Khordha *before* activating routing recommendations.
- **Difference-in-Differences (Year 1):** Compare pilot districts (Sundargarh, Khordha) against matched non-pilot mining/urban Odisha districts (`Keonjhar`/`Angul` and `Cuttack`/`Puri` — finalised with CoERS) using `eDAR` timestamps, controlling for traffic volume and rainfall.
- **Equity Stratification:** Disaggregate outcomes by rural vs urban, 2W/pedestrian vs 4W, night (`20:00–06:00`) vs day, and ingress channel (`2G keypad` vs `<50 KB` PWA) to catch hidden digital-divide bias.

---

## 4. UN SDG & National Target Mapping

| SDG / National Goal | Target | How `RAHAT-SETU v2.1` Contributes |
|---|---|---|
| **SDG 3.6** *(Good Health)* | Halve global deaths and injuries from road traffic accidents | Directly attacks **post-crash mortality drivers** (transfer traps, delayed CT/airway prep, bystander hesitation) in India's rural/NH corridors (`71.5%` of deaths rural, 2025). |
| **SDG 3.8** *(Universal Health Coverage)* | Financial risk protection & access to essential health services | Protects **`PM-RAHAT` `₹1.5L/7d` cashless continuity** via `Temp-UUID → ABHA` (`F-07`) and `24h/48h eDAR` SLA clocks (`F-09`) — keeping families from selling land at private ER gates. |
| **SDG 11.2** *(Sustainable Transport)* | Safe, accessible transport systems for all, esp. vulnerable road users | Protects **2W riders (`48.1%` Odisha) and pedestrians (`20.4%` India)**, working-age adults (`63.9%` India ages 18–45). |
| **SDG 16.6** *(Accountable Institutions)* | Effective, transparent, accountable public institutions | Hash-chained `CT:DOWN` audit logs (`F-14`), anti-fraud `Rah-Veer` quorum (`F-04`), and open `FHIR R4` reporting reduce corruption & discretionary denials. |
| **UN Decade of Action (2021–2030)** | Pillar 5 — Post-Crash Response | Operationalises India's statutory `MV Act s.134A` + `s.162` (`PM-RAHAT`) promises inside real rural districts. |

---

## 5. Human Story *(Composite Illustrative Narrative — Mike Ross Lens)*

> *Transparency Note: **Ramesh, Bikash, Prakash, Sunita, Dr. Nayak, and SI Biswal** are **composite fictional characters** illustrating verified Odisha NH-143 geography, statutes, and hospital profiles — **not** real patient records or testimonials.*

**`23:10 IST`, Rajamunda / Lahunipara, `NH-143` (Sundargarh District).**  
Ramesh, 46, runs a small roadside tea-and-meals dhaba. He owns a battered 2G keypad phone with a cracked screen, speaks Odia, and knows two truths from neighbours: *"if you call police, you spend three mornings at court; if you drop a bleeding boy at the wrong clinic, they yell at you for money."*

A coal tipper clips an unhelmeted 24-year-old biker — Bikash, riding home toward Sambalpur. Bikash lies unresponsive on wet tarmac. Ramesh remembers the yellow metal plate bolted beside his tea kettle — *missed call, Odia voice, no police trouble*. He dials and hangs up. Four seconds later, a calm Odia voice asks three keypad taps: `1` (bike/head), `2` (heavy bleeding), `3` (not waking up). His cell sector pins Rajamunda; the voice reads him **six digits: `849217`**. No app downloaded. No Aadhaar asked. His name stays invisible under **`MV Act s.134A`**.

At **`23:18 IST`**, Prakash's `108` ambulance starts its engine. His old habit — and Google Maps — say **`CHC Lahunipara`, 6 minutes away**. What the generic map doesn't know is that CHC Lahunipara has **no 24×7 CT scanner** — and under **Odisha's 10 December 2026 `108` SOP**, once a stable crash victim is dropped at an empanelled hospital, `108` is **prohibited** from carrying him onward. Prakash sees one crisp amber line: **`SKIP CHC Lahunipara (No CT). → JP Hospital, Dandiapali, Rourkela (75m, 128-slice CT, GJAY, ACK).`**

At JP Hospital's **already-staffed 24×7 `Arogya Mitra` desk**, Sunita hears the chime. She didn't lose a single ER nurse from a bedside. She glances at her shift pulse (`CT:Y, ICU:4`), hits **`ACCEPT`**, and a pre-filled **`TMS 2.0` intake draft** appears *60 minutes before the siren arrives*. Upstairs, Dr. Nayak sees one quiet line — `M2, H0, B1, U1` — and wakes the CT technician and blood bank.

Back in Sambalpur, Bikash's mother gets a short **Odia SMS**: exact hospital name, exact ward desk, **`₹1.5 lakh` cashless `PM-RAHAT` registered — no gate deposit**. She doesn't lose three panicked hours ringing four wrong clinics.

At **`00:35 IST`**, the stretcher rolls straight toward CT. Prakash taps `849217` once on the TLS desk terminal — locking Ramesh's anti-hijack **`Rah-Veer` claim**, impossible for anyone who saw the SMS to steal — and starting the **`48:00:00` police `eDAR` clock**.

At **`06:30 IST`**, SI Biswal at Lahunipara PS opens his screen — no blank form, no scribbled GPS. **`DIGIPIN 2M2-KC6-K2TM`**, `TMS 2.0` ID, and timestamp are pre-filled. A two-minute check and **one click (`Authenticate`)** clears Days 2–7 of Bikash's cashless ICU care — and queues Ramesh's **`₹25,000` `Rah-Veer`** reward safely into PFMS.

**The economics of that night?** Across every district in Odisha, keeping that invisible wire running costs **`₹1.68 lakh` a year** — less than one-fifteenth of a single ambulance.
