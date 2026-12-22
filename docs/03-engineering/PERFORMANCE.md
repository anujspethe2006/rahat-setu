# PERFORMANCE — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (Routing & Sim) + Anuj Pethe (PWA)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [FRONTEND](FRONTEND.md) · [BACKEND](BACKEND.md) · [TESTING](TESTING.md) · [COST](../05-ops/COST.md)

---

## 1. Status Labeling Discipline (`Rule 02`)

Every metric in this document is explicitly labeled:
- **`TARGET`** — Design engineering objective to be verified by automated benchmarks.
- **`BUDGET`** — Hard CI ceiling (build fails if exceeded).
- **`BASELINE`** — Published external/hardware constraint (e.g., GSM-7 160 septets, EDGE bandwidth).
- **`PENDING_RUN`** — Benchmark script defined; empirical measurement not yet captured.

*Zero unmeasured latency or throughput claims are reported as accomplished facts.*

---

## 2. Service Level Objectives (SLOs) & SLIs

### 2.1 Core Emergency Workflow SLOs (`F-01`..`F-10`)
| Workflow / Endpoint | SLI Definition | MVP (`TARGET`) | v1 Pilot (`TARGET`) | Measurement Source |
|---|---|---:|---:|---|
| **SMS Codec & Commit** (`API-01`, `API-02`) | Server ACK latency p50 / p95 / p99 | `<20 / <60 / <120 ms` | `<40 / <150 / <300 ms` | FastAPI request timer |
| **`ETDC` Ranker** (`API-03`, ~25–789 hosp) | In-memory matrix score p50 / p95 | `<10 / <35 ms` | `<30 / <100 ms` (incl. OSRM cached) | `etdc_router` span |
| **Live OSRM Route Refresh** (fallback safe) | External call timeout ceiling | N/A (local matrix) | p95 `<400 ms`; hard abort `800 ms` → matrix | `osrm_client` histogram |
| **PMAM 1-Tap ACK SLA** (`F-06`, `API-04`) | Desk click → DB commit + cascade start | Web **`90 s`** window; SMS **`180 s`** fallback | Same; **`≥95%`** acknowledged before expiry | `dispatch_offers` delta |
| **Hospital Heartbeat TTL** (`F-06`, `API-05`) | Max pulse age before decay penalty | **`4 h` TTL** (`14,400 s`) | Same + 10s voice confirm if missed | `pulse_decay` job |
| **Atomic Reveal** (`API-06`) | Transaction commit p95 | `<30 ms` (SQLite WAL) | `<120 ms` (RDS PG `FOR UPDATE`) | API span |
| **`eDAR` Police SLA Nudge** (`F-09`) | Delivery lag of `T-6h` `SL` frame | `<60 s` from threshold | `<120 s` to DLT SMSC queue | `sms_deliveries` |
| **Platform Availability** | Monthly uptime (`API-01..08`, `API-12`) | Demo 100% local | **`99.9%`** (43.8 min/mo error budget) | Synthetic probe (`ap-south-1`) |
| **End-to-End Scene→PMAM Alert** | Missed-call/SMS/PWA → desk chime | `<5 s` local | p95 **`<15 s`** (excl. telecom SMSC queue) | `audit_events` delta |

---

## 3. `<50 KB` Pre-Cached Field PWA Budget (`F-03` — `BUDGET`)

Enforced on every build via `scripts/check_pwa_size.mjs` (brotli/gzip measured against the `dist/` pre-cache manifest):

| Asset | Hard Gzip Budget (`BUDGET`) | Strategy to Hold Budget |
|---|---:|---|
| `index.html` + manifest | `2.0 KB` | Inline theme-color, zero external preloads |
| `sw.js` (cache-first SW) | `1.5 KB` | Hand-written ES module; zero Workbox runtime |
| App JS (`React 19` slim? Check note!) | `32.0 KB` | **Important engineering check below** |
| CSS (Tailwind v4 subset) | `5.0 KB` | Only utility classes used in `field-pwa/src/` |
| Inline SVG 4-icons + logo | `3.5 KB` | Hand-minified `<path>` sprites (`svgo`) |
| `en.json` + `or.json` strings | `3.6 KB` | Flat key-value JSON (~35 strings each) |
| External webfonts / map tiles | **`0.0 KB`** | System fonts (`Nirmala UI` / `Bahnschrift` / `Segoe UI`) |
| **TOTAL PRE-CACHED** | **`47.6 KB` (ceiling `<50.0 KB`)** | **2.4 KB safety headroom** |

> [!WARNING]
> **Critical Build Check (`React 19.3.1` runtime size!):** Standard `react` + `react-dom/client` gzipped alone is roughly **`~42–48 KB`**, which would breach the **`<50 KB`** total pre-cache budget of `apps/field-pwa/`! **Decision to validate during H4–H12:** Either build `apps/field-pwa/` as **zero-framework vanilla TypeScript + Vite 8.4.5** (achieving **`~8–14 KB` gzipped total!** while keeping `React 19.3.1` for `apps/web/`), OR swap `preact/compat` (`~4 KB` gzip). Document the final measured build size in `README.md` before H72. *(This is flagged to the parent agent as an engineering catch.)*

---

## 4. Low-End Device & 2G / 3G Network Targets

**Reference Rural Hardware (`P-01` / `Rakshak` repeat volunteer):**
- Keypad 2G phone (`Nokia 105` / `JioPhone` class): **zero web payload** — uses Missed Call / Odia IVR / `2G-TXT` (`38 B` / `38` GSM-7 septets).
- Low-end Android Go smartphone: `1–2 GB RAM`, quad-core A53 CPU, `360×640` viewport, flaky `EDGE 2G` (`~50–100 kbps`, RTT `400–800 ms`, `BASELINE`).

| Metric | 2G EDGE Throttled (`TARGET`) | Slow 3G (`TARGET`) | Verification Method |
|---|---|---|---|
| **Single-segment SMS payload** (`F-01`) | **`38–89` GSM-7 septets** (`≤160`) | Same | `pytest` exact septet counter |
| **Cold first load (`field-pwa`)** | `<6.5 s` (if vanilla TS `~12 KB` gzip) | `<2.5 s` | Playwright CDP network emulation |
| **Warm cached load (`field-pwa`)** | **`<300 ms`** (Service Worker offline) | `<300 ms` | Playwright offline mode |
| **Total 4-tap alert flow** | **`<6.0 s`** user time (`R-06`) | `<6.0 s` | Usability test |
| **Peak JS heap (`field-pwa`)** | `<25 MB` | `<25 MB` | Chrome DevTools Memory |
| **Peak JS heap (`apps/web` w/ MapLibre)** | Desktop/Desk tablet (`≥4 GB RAM`) | `<180 MB` | DevTools Performance |

---

## 5. Load Test Plan (`k6` — `PENDING_RUN`)

Statewide sizing anchor from MoRTH/Odisha 2025 (`BASELINE`): `12,782` crashes/year across 30 districts ≈ **`35` crashes/day average**, **`~150–200` crashes/day peak monsoon/festival surge**, i.e. **`<0.05` RPS average**! The real concurrency risk is **bursty SMS floods (`R-08`)**, **simultaneous district `pulse` refreshes at shift change (08:00 / 20:00 IST)**, and **parallel `reveal` race attempts (`R-04`)**.

| Scenario | Virtual Users / Rate | Duration | Pass Criteria (`TARGET`) |
|---|---|---|---|
| **Baseline Ops Day** | `20` VUs (mixed `API-01..API-11`) | `5 min` | p95 `<150 ms`, `0%` 5xx |
| **Shift-Change Pulse Herd** | `789` hospitals sending `API-05` in `60 s` (`~13.2` RPS) | `2 min` | p95 `<250 ms`, SQL/DB CPU `<60%` |
| **SMS Flood Abuse (`R-08`)** | `200` req/s from 5 simulated MSISDNs | `30 s` | Token bucket returns `429` within `<10 ms`; valid callers stay `<200 ms` |
| **Reveal Race (`R-04`)** | `50` parallel `API-06` POSTs on 1 `incident_id` | `10 s` | **Strictly 1× `200`**, `49× 409`/`423`; zero double claim rows |

```javascript
// tests/load/shift_change.js (k6 outline — run against staging PG, never prod DLT!)
import http from "k6/http";
import { check } from "k6";

export const options = {
  scenarios: {
    pulse_herd: { executor: "constant-arrival-rate", rate: 15, timeUnit: "1s", duration: "2m", preAllocatedVUs: 30 },
  },
  thresholds: {
    http_req_duration: ["p(95)<250"],
    http_req_failed: ["rate<0.001"],
  },
};

export default function () {
  const res = http.post(`${__ENV.BASE_URL}/v2/hospitals/JPRKL01/pulse`,
    JSON.stringify({ ct_ok: true, icu_free: 4, ct_queue_min: 6 }),
    { headers: { "Content-Type": "application/json", Authorization: `Bearer ${__ENV.PMAM_JWT}` } });
  check(res, { "200 OK": (r) => r.status === 200 });
}
```

---

## 6. Cost-Performance Trade-Offs (Aligned with `v2.0` Bottom-Up Model)

| Choice | Perf Trade-Off | Annual Cost Impact (`INR`, incl. 18% GST) | Verdict |
|---|---|---:|---|
| **SQLite WAL (MVP)** vs RDS PG | Single-writer lock, `<100` RPS fine | **`₹0`** vs `~₹40k+`/yr | Keep SQLite for hackathon; switch to RDS PG `db.t3.small` (`USD 35.77/mo`) for pilot |
| **Single `t3.small` + `db.t3.small` (`ap-south-1`)** | `~2 vCPU / 2 GB` comfortably handles `35` crashes/day (`<1%` avg load) | **`₹86,840`/yr** (pilot cloud line) | Right-sized; `3.5×` HA scale (`₹3,03,939`/yr) covers all 30 districts |
| **Cached Corridor Matrix** vs Live Google Directions | `~5 ms` local vs `~250 ms` paid API; slightly stale traffic | Saves lakhs/yr vs per-request Google Maps billing | Use local OSRM (`ODbL`, free) + monsoon multiplier sweep (`-20%/-40%`) |
| **ASCII GSM-7 (`≤89` septets)** vs Unicode Odia SMS | Less rich bystander text vs **1 SMS segment instead of 3–4 UCS-2 segments!** | Cuts DLT SMS bill **3–4×** (`₹20,060`/yr pilot!) | ASCII for machine frames (`CR/AK/SL`); Odia UCS-2 reserved strictly for `F-15` Family Card |
| **Bhashini Cloud ASR** (`F-13`) vs On-Device Whisper | Cloud needs 3G/4G + `~1–3 s` RTT; on-device Whisper >`75 MB` breaks rural phones | Optional API cost (only invoked when user taps mic online) | Keep cloud-optional; 4-tap `<6s` icons handle offline & noisy scenes |

*Whole-system anchors from [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) / blueprint: **`₹3.56L/yr`** 1-district pilot · **`₹50.45L/yr`** (`₹1.68L/dist/yr`) 30-district state · break-even **`0.55 lives/yr`** at conservative 2018 fatality cost baseline (`₹91.16L`).*
