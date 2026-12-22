# FINANCIALS — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** (`Road Safety Innovation Challenge & Hackathon 2027`, IIT Madras CoERS × PanIIT Odisha) · Owner: **Team Savyasachi** — Rishabh Shah (Lead), Suraj Saggam, Anuj Pethe · Status: Draft v0.1 · Last updated: 2026-12-23  
> Related: [BUSINESS_MODEL](BUSINESS_MODEL.md) · [PROCUREMENT](PROCUREMENT.md) · [COST](../05-ops/COST.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)

> **Transparency Label:** Section 1 cost lines are **Python-verified bottom-up quotes** (Dec 2026 pricing, incl. 18% GST, `1 USD = ₹92.78`). Section 3 multi-year projections are an **illustrative planning model** — explicitly tagged with every assumption so judges can stress-test any cell.

---

## 1. Verified 5-Line Bottom-Up Direct Cost (`₹`, Incl. 18% GST)

| Cost Line | Basis / Verified Dec 2026 Rate | 1-Dist Pilot / Yr | 30-Dist State / Yr |
|---|---|---:|---:|
| **1. DLT SMS** | PE `₹5,900` incl. GST + `60k SMS/dist × ₹0.20` (pilot) / `₹0.18` bulk state, +18% GST | **`₹20,060`**\* | **`₹3,88,220`**\*\* |
| **2. IVR / Missed Call** | Exotel Believer (`₹19,999/11mo` → 12mo, incl. 10,364 cr); Influencer (`₹49,499/11mo` → 12mo, net 42,545 cr vs 90k min), +18% GST | **`₹25,744`** | **`₹1,19,715`** |
| **3. Cloud (`ap-south-1`)** | EC2 `t3.small` (`$15.33`) + RDS PG `db.t3.small` (`$35.77`) + gp3/logs (`$15`) = `$66.10/mo × 12 × ₹92.78 × 1.18`; `×3.5` HA for state | **`₹86,840`** | **`₹3,03,939`** |
| **4. Training & Kits** | `40` hosp + `25` PS × `₹1,200` + `300` `Rakshak` × `₹150` = `₹1,23,000`/dist; **30% scale disc.** for 30 dist | **`₹1,23,000`** | **`₹25,83,000`** |
| **5. Ops & Security Audit** | Pilot: `0.25 FTE × ₹25k/mo + ₹25k` audit; State: `60% FTE + ₹3L` STQC audit | **`₹1,00,000`** | **`₹16,50,000`** |
| **TOTAL Direct Cost / Yr** | **Per-district state average: `₹1,68,162/dist/yr`** | **`₹3,55,644` (`₹3.56L`)** | **`₹50,44,874` (`₹50.45L`)** |
| **Buffett `+30%` Stress Test** | Covers SMS spikes, inflation, extra desk retraining | **`₹4,62,337` (`₹4.62L`)** | **`₹65,58,336` (`₹2.19L/d`)** |

*\*Reconciliation note: `₹20,060 = ₹5,900 + (60,000 × ₹0.20 × 1.18)` — corrected from an earlier draft arithmetic slip (`₹14,357`).*  
*\*\*Enterprise SMS slab (`₹0.16`/SMS): DLT line drops to `₹3,45,740` → state total **`₹50,02,394` (`₹50.02L`)**.*

### Value-for-Money Benchmarks (Verified)
- **vs 1 Odisha `108` Ambulance (`₹111 Cr / 428 = ₹25.93L`):** Buys **`7.29×`** 1-district pilot-years OR **`15.42×`** state district-years!
- **vs EMAS Phase-II Annual Budget (`₹2,398.45 Cr / 5 yr = ₹479.69 Cr/yr`):** Whole-state `RAHAT-SETU` = **`0.105%`** (`0.137%` under `+30%` stress)!
- **vs Conservative 2018 Fatality Cost Baseline (`₹91.16L`/death; grievous `₹3.64L`; minor `₹77,938` — World Bank Feb 2021 / MoRTH-DIMTS-TRIPP):**
  - 1 life saved = **`25.63×`** 1-dist pilot cost / **`1.81×`** whole-state annual cost.
  - **Whole-state break-even = `0.55 lives/yr`** (`0.72` at `+30%` stress) = **`0.0085%`** of Odisha's `6,483` deaths (2025)!

---

## 2. B2G Unit Economics *(Per-State / 30-District Contract Basis — Illustrative)*

| Metric | Target Value | Assumption / Basis |
|---|---|---|
| **Annual Contract Value (ACV)** — 30-dist State | **`₹67.50L/yr`** *(ex-GST)* | `₹2.25L/dist/yr` × 30 districts *(still `0.141%` of EMAS Ph-II!)* |
| **Direct Cost of Delivery (COGS)** | **`₹42.75L/yr`** *(ex-GST)* | Derived from `₹50.45L / 1.18` direct stack + training + STQC |
| **Gross Margin (Ongoing Y2+ Renewal)** | **`~36.7%`** *(before central R&D)* | Training & kits drop ~40% in Y2 renewals → steady-state GM trends **`50–58%`** |
| **B2G Customer Acquisition Cost (CAC)** | **`₹12L–₹18L`** *(pilot-to-state)* | Travel, stakeholder workshops, GeM/RFP tender prep, pilot subsidy *(halved if CSR-funded!)* |
| **Gross-Profit Payback Period** | **`6–10 months`** | Including one-time `₹10L` state integration fee (`R3`) |
| **3-Year LTV** *(conserv. 3-yr state retention, 50% avg GM)* | **`~₹1.01 Cr`** | `3 × ₹67.5L × 50%` (excludes expansion modules `F-16`/`F-18`) |
| **LTV : CAC** | **`~5.6×` – `8.4×`** | Healthy B2G DPI range; risk is **tender cycle lag (6–12 mo)**, mitigated by grants/CSR |

---

## 3. 3-Year Financial Projection *(Illustrative Planning Model — `₹ Lakh`, Ex-GST)*

*Key assumptions: Y1 = 2-district Odisha pilot (H1, CSR/grant) → 15–30 dist state onboarding (H2); Y2 = Full Odisha (30 dist) + 1 expansion state pilot (10 dist); Y3 = 3 states (90 dist total) + 2 CSR corridor analytics contracts. Lean team (3 founders + 2–6 engineers/field ops).*

| Line Item (`₹ Lakh`) | Year 1 (FY 2027–28) | Year 2 (FY 2028–29) | Year 3 (FY 2029–30) |
|---|---:|---:|---:|
| **Districts Live (Exit)** | `30` *(avg 12 billed)* | `40` *(30 full + 10 H2)* | `90` *(3 states)* |
| B2G District Licences (`₹2.25L/d/yr`) | `27.0` | `78.8` | `180.0` |
| State Integration Fees (`R3`) | `10.0` | `10.0` | `20.0` |
| CSR Pilot / Corridor Analytics (`R1`, `R4`) | `8.0` | `12.0` | `24.0` |
| **Total Operating Revenue** | **`45.0`** | **`100.8`** | **`224.0`** |
| Direct Hosting, SMS, IVR, Kits, STQC (`COGS`) | `(24.5)` | `(46.0)` | `(82.0)` |
| **Gross Profit** *(GM%)* | **`20.5` (`45.6%`)** | **`54.8` (`54.4%`)** | **`142.0` (`63.4%`)** |
| Engineering & Product Team *(incl. founder stipend)* | `(24.0)` | `(48.0)` | `(78.0)` |
| Field Ops, B2G Sales, Legal (`CDSCO`/`DPDP`), Travel | `(12.0)` | `(18.0)` | `(30.0)` |
| **EBITDA (Pre-Grant)** | **`(15.5)`** | **`(11.2)`** | **`+34.0`** |
| **Non-Dilutive Grants / Awards *(Target)*** | **`+25.0`** | **`+15.0`** | **`0.0`** |
| **Net Cash Change (Incl. Target Grants)** | **`+9.5`** | **`+3.8`** | **`+34.0`** |

*(Sensitivity warning: Government payments commonly slip **90–150 days** post-invoice (`GFR` billing verification). Maintain **6 months working-capital runway (~`₹25L–₹30L`)** before signing multi-state rollouts!)*

---

## 4. Funding Needs & Non-Dilutive Grant / Competition Sources

**Total Pre-Scale Capital Target (Next 18 Months): `₹40L–₹55L`** *(keeps equity intact until 2-state traction!)*

| Source | Typical Ticket / Mechanism | Best Use of Funds | Status / Verification Action |
|---|---|---|---|
| **CoERS / PanIIT Road Safety Hackathon 2027** | **₹1,00,000** (1st place Theme 03; ₹60k 2nd; ₹40k 3rd) | Initial `TRAI DLT` (`₹5,900`), domain, hosting & Sundargarh field reconnaissance | Active submission — **26 Dec 2026** |
| **CSR Pilot Grant (MCL / Highway / Mining)** | **`₹5L–₹10L`** *(Section 135 Schedule VII — Road Safety / Rural Healthcare)* | Full 90-day **Sundargarh (`NH-143`)** mining-corridor pilot + `200` dhaba QR kits + `300` `Rakshak` kits | Pitch MCL at **9 Jan 2027** summit |
| **Startup India Seed Fund Scheme (`SISFS`)** | Up to **`₹20L`** PoC/prototype grant (via DPIIT-recognised incubator; verify active 2027 cohort cap & tranche terms!) | Core platform hardening, `STQC` pre-audit, `ABDM`/`eDAR` sandbox adapters, `CDSCO` legal opinion | Verify open incubator cohorts (**Feb 2027**) |
| **MeitY Startup Hub (`MSH` / `TIDE 2.0` / `GENESIS`)** | **`₹7L–₹25L`** prototype / GovTech grant *(verify live scheme window on `msh.meity.gov.in`)* | Odia Bhashini dialect/noise eval (`M-02`), `NIC MeghRaj` portability, `DPDP` Ph3 compliance | Apply **Q1 2027** via Odisha incubator |
| **Odisha State Startup Policy / Innovation Grant** | Monthly sustenance + product-dev grant *(verify active Startup Odisha portal terms for 2027!)* | Founder runway during **90-day Khordha + Sundargarh** field ops | Register Odisha entity (**Q1 2027**) |
| **Philanthropy / Global Road Safety Funds** | `$25k–$100k` *(e.g., road-safety / LMIC EMS foundations)* | Independent **IIT Bhubaneswar** 90-day RCT/controlled eval + open-sourcing `RS2` GSM-7 spec | Apply **H2 2027** post-pilot data |

*(Notice: Zero premature VC dilution! Raise institutional seed equity only **after** signed 30-district Odisha B2G renewal makes multi-state replication predictable.)*
