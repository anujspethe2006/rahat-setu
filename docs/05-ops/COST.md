# COST — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead / Finance)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [INFRASTRUCTURE](INFRASTRUCTURE.md) · [SLA](SLA.md) · [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [BUSINESS_MODEL](../07-business/BUSINESS_MODEL.md) · [FINANCIALS](../07-business/FINANCIALS.md)

---

## 1. Cost Basis & FX Assumptions

- **Exchange Rate:** `1 USD = ₹92.78` *(December 2026 benchmark, per blueprint v2.0)*
- **Tax Basis:** **All totals include 18% GST** unless explicitly marked pre-tax.
- **Data Residency:** AWS `ap-south-1` (Mumbai) pricing; zero recurring license fees (FastAPI, PostgreSQL/PostGIS, MapLibre, OSRM, React, Vite, `DIGIPIN` are open-source).
- **Arithmetic Verification:** Every annual figure below is verified in Python against [`rahat-setu-v2-blueprint.md`](../../../rahat-setu-v2-blueprint.md).

---

## 2. Bottom-Up Annual Odisha Deployment Budget (5-Line Blueprint — Verified, Incl. 18% GST)

| # | Cost Line | Calculation Basis | 1-District Pilot / Yr | 30-District State / Yr |
|---|---|---|---:|---:|
| **1** | **TRAI DLT SMS** | PE registration `₹5,900` (incl. GST) + `60,000 SMS/dist/yr × ₹0.20` (pilot) / `₹0.18` (bulk state) × `1.18` GST | **`₹20,060`**¹ | **`₹3,88,220`**² |
| **2** | **IVR / Missed Call (Exotel)** | Pilot: Believer `₹19,999/11mo → 12mo` (incl. `10,364` cr) × `1.18` GST. State: Influencer `₹49,499/11mo → 12mo` net of `42,545` cr vs `90,000 min` × `1.18` GST | **`₹25,744`** | **`₹1,19,715`** |
| **3** | **Cloud (`ap-south-1`)** | Pilot: `EC2 t3.small` (`$15.33`) + `RDS PG db.t3.small` (`$35.77`) + `gp3/logs` (`$15.00`) = `$66.10/mo × 12 × 92.78 × 1.18`. State: `× 3.5` HA | **`₹86,840`** | **`₹3,03,939`** |
| **4** | **Training & Kits** | Per district: `(40 hosp + 25 PS) × ₹1,200 + 300 Rakshak × ₹150 = ₹1,23,000`. State: `× 30 × 0.70` (30% scale discount) | **`₹1,23,000`** | **`₹25,83,000`** |
| **5** | **Ops & Security Audit** | Pilot: `0.25 FTE × ₹25k/mo × 12 (₹75k) + ₹25k audit`. State: Ops SRE/retainer (`₹13.50L`) + `₹3L` STQC audit³ | **`₹1,00,000`** | **`₹16,50,000`** |
| | **TOTAL / Year** | Exact sum of lines 1–5 | **`₹3,55,644`** (`₹3.56L`) | **`₹50,44,874`** (`₹50.45L`) |
| | **Per District / Year** | `TOTAL / districts` | **`₹3,55,644 / dist`** | **`₹1,68,162 / dist`** |
| | **Buffett `+30%` Stress Test** | Covers FX slip, SMS overages, monsoon retries | **`₹4,62,337`** (`₹4.62L`) | **`₹65,58,336`** (`₹2.19L/dist`) |

**Footnotes (Audit Trail):**
1. **Corrected arithmetic:** Earlier council Round 2 slipped to `₹14,357`; exact formula is `5,900 + (60,000 × 0.20 × 1.18) = 5,900 + 14,160 = ₹20,060`.
2. **Bulk `₹0.16` SMS slab sensitivity:** At `₹0.16/SMS` enterprise state tender slab: `5,900 + (1,800,000 × 0.16 × 1.18) = ₹3,45,740` → **30-district total drops to `₹50,02,394/yr` (`₹50.02L`, `₹1,66,746/dist/yr`)**.
3. **Ops FTE Transparency Note (Flagged for Finance Q&A):** Blueprint line 5 writes `"state 60% FTE + ₹3L STQC = ₹16,50,000"`. At `₹13.50L/yr` ops (`₹16.50L − ₹3.00L STQC`), `"60% FTE"` equals **`0.60` of a `₹1.875L/mo` fully loaded senior SRE/managed-ops retainer** (i.e., `₹1,12,500/mo × 12`), **NOT** `0.60 × ₹25k/mo` (`₹1.80L/yr`). Re-state explicitly as *"0.60 senior SRE / managed-ops retainer (`₹1.125L/mo` blended) + `₹3L` STQC"* in the final tender sheet!

---

## 3. Variable Monthly Infra & Comms Cost at `100` / `10k` / `1M` Incidents/Month

*(Pure variable + cloud run-rate — **excludes** one-time training kits & human Ops/STQC retainers shown in Section 2.)*

| Assumptions per Incident | `100` inc/mo *(Block / Shadow Pilot)* | `10,000` inc/mo *(Statewide Active)* | `1,000,000` inc/mo *(National / Surge)* |
|---|---|---|---|
| **SMS volume (`10 SMS/inc`)** | `1,000` SMS (`@ ₹0.20`) | `100,000` SMS (`@ ₹0.18`) | `10,000,000` SMS (`@ ₹0.14`) |
| **IVR minutes (`0.5 min/inc` blended)** | `50` min (within Believer) | `5,000` min (Influencer + overage) | `500,000` min (SIP trunk `@ ₹0.45/m`) |
| **DLT SMS** *(incl. PE `₹5,900/12` + 18% GST)* | `₹728` | `₹21,732` | `₹16,52,492` |
| **IVR / Missed Call** *(incl. 18% GST)* | `₹2,145` | `₹7,026` | `₹2,83,200` |
| **Cloud (`ap-south-1`, incl. 18% GST)**¹ | `₹7,237` (`$66.10`) | `₹29,160` (`$266.35`) | `₹5,25,506` (`$4,800`) |
| **Maps / Tiles / OSRM Egress**² | `₹0` (self-hosted) | `₹0` (self-hosted) | `₹53,100` (`₹45k + GST`) |
| **Optional `M-02` ASR Contingency**³ | `₹0` (Bhashini govt API) | `₹177` (30% × `₹0.05` resv.) | `₹14,160` (30% × `₹0.04` resv.) |
| **TOTAL / Month (Incl. 18% GST)** | **`₹10,110 / mo`** | **`₹58,095 / mo`** | **`₹25,28,458 / mo`** |
| **Cost per Incident (`₹ / inc`)** | **`₹101.10`** | **`₹5.81`** | **`₹2.53`** |

**Scale Sanity Check:**
- Per `MoRTH 2025`, India recorded **5,03,945** accidents/year (**~42,000/month**). Thus **`1,000,000` incidents/month represents ~23.8× India's entire monthly crash volume** — covering false alarms, bystander duplicates, drills, and multi-country/BIMSTEC scale!
- ¹ At `10,000 inc/mo`, `$266.35/mo` includes `$35/mo` incremental budget for AWS WAF + S3 Object Lock WORM + CloudWatch retention **above** the blueprint's `$231.35/mo` bare HA compute+DB line (`₹3,03,939/yr ÷ 12 = ₹25,328/mo`).
- ² Self-hosted **OSRM** + **Protomaps / MapLibre** avoid `Google Maps Distance Matrix` fees (`~$5/1k` elements, which would add `~₹14L+/mo` at 1M incidents!).
- ³ `M-01` (`ETDC` scorer) and `M-03` (text normalizer) are deterministic (`₹0` LLM tokens); `M-02` uses govt Bhashini Dhruva API (`₹0` base) with a small contingency reserve for commercial/GPU failover.

---

## 4. Public-Finance Benchmarks & Break-Even Math

| Benchmark | Value | Comparison vs RAHAT-SETU v2.1 |
|---|---|---|
| **1 Odisha `108` Ambulance** *(₹111 Cr / 428 vehicles)* | **`₹25,93,458`** | Buys **`7.29` pilot district-years** or **`15.42` state district-years** |
| **EMAS Phase-II Annual Budget** *(Odisha)* | **`₹479.69 Cr / yr`** | Whole 30-district state = **`0.105%`** of 1-year EMAS Ph-II |
| **Conservative 2018 Fatality Cost Baseline** *(World Bank / MoRTH-DIMTS-TRIPP)* | **`₹91.16 L / life`** | **1 life saved** = **`25.63×`** pilot cost or **`1.81×`** whole-state annual cost |
| **Break-Even Lives Saved (30 Districts)** | **`0.55 lives / yr`** | **`0.0085%`** of Odisha's `6,483` deaths (`0.72 lives/yr` at `+30%` stress test) |

---

## 5. Free Tiers, Sponsor Credits & Optimisation Levers

| Lever | Savings Impact | Status / Notes |
|---|---|---|
| **Hackathon MVP (`Rule 03` Offline)** | **`₹0/mo`** | Local SQLite + Vite + static GeoJSON |
| **AWS Activate / Startup India** | `$1,000–$100,000` credits | Offsets Year 1–2 pilot cloud (`₹86.8k–₹3.04L/yr`) |
| **NIC MeghRaj / OCAC Bhubaneswar** | Up to `100%` of cloud line post-MOU | Govt sovereign hosting transition (`v2`) |
| **TRAI Bulk Enterprise SMS (`₹0.16` vs `₹0.20`)** | `-₹42,480/yr` statewide (`₹0.18→₹0.16`) | State-level C&T / Home Dept consolidated PE header |
| **ARM Graviton (`t4g.small`) + 1-Yr RI** | `-20%` to `-38%` EC2/RDS | Apply after 90-day pilot locks in |
| **ASCII GSM-7 Strict `<160 B` Frames** | **`-50%` to `-66%`** SMS segments | Prevents UCS-2 Odia Unicode splitting (`67 chars/seg` trap!) on operational frames (`CR`/`AK`/`SL`) |
| **Pre-Cached `<50 KB` Field PWA (`F-03`)** | Negligible CDN egress | Saves bandwidth & CloudFront costs on rural 2G/3G |
