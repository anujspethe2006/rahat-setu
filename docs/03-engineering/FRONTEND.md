# FRONTEND — RAHAT-SETU v2.1

> Project: **RAHAT-SETU v2.1** · Owner: **Anuj Pethe (Frontend Lead, Team Savyasachi)** · Status: Draft v0.1 · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [ARCHITECTURE](ARCHITECTURE.md) · [API_SPEC](API_SPEC.md) · [DESIGN_SYSTEM](../02-design/DESIGN_SYSTEM.md) · [UI_SPEC](../02-design/UI_SPEC.md) · [LOCALIZATION](../02-design/LOCALIZATION.md) · [PERFORMANCE](PERFORMANCE.md)

---

## 1. Dual-App Frontend Architecture

RAHAT-SETU splits the client surface into **two deliberately isolated Vite apps** so emergency field users never download desktop map bundles:

| App | Path | Audience | Bundle Target (gzip) | Runtime Profile |
|---|---|---|---:|---|
| **Field PWA** (`F-03`, `F-01`, `F-02`, `F-13`) | `apps/field-pwa/` | `P-01` Bystander (fallback), `Rakshak` repeat volunteer, `P-03` EMT | **`<50 KB` total pre-cached** (`HTML+CSS+JS+SVG`) | 2G/3G, 1–2 GB RAM Android Go, offline-first |
| **3-View Ops Console** (`F-06`, `F-09`, `F-10`, `F-11`, `F-15`) | `apps/web/` | `P-03` `108` Dispatcher, `P-04` `Arogya Mitra` (PMAM), `P-05` ER Physician, `P-06` Police SI (`eDAR`) | `<350 KB` initial shell (MapLibre chunk lazy-loaded) | Desktop / tablet at PHC/GJAY desk & PS |

**Core Stack (from [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md)):**
- **React `19.3.1`** + **TypeScript `5.x`** (strict mode)
- **Vite `8.4.5`** (Rolldown bundler, multi-target chunking)
- **Tailwind CSS `4.3.5`** (CSS-first `@theme` tokens matching CoERS IIT Madras visual DNA)
- **MapLibre GL `4.x`** (used **only** in `apps/web/`, never in `apps/field-pwa/`)
- **Browser APIs only for MVP:** `navigator.geolocation`, `crypto.subtle` (SHA-256 `Mode B` commitment in `field-pwa`), `sms:` URI composer, Service Worker + Cache Storage (`apps/field-pwa/`).

> **Non-Goal Guardrail (`R-05`):** Zero UI strings may display diagnostic conclusions (e.g., *"Severe TBI detected"*, *"Intracranial bleed probability"*). Every severity banner renders strictly logistics/routing flags (`M2`, `H0`, `B1`, `U1`, `LV:RED`, *"Non-diagnostic pre-arrival notice — clinical assessment by ER physician"*).

---

## 2. Folder Conventions

```text
apps/
├── field-pwa/                        # Pre-cached <50 KB zero-map emergency trigger (F-03)
│   ├── index.html                    # Inline critical CSS + manifest link + meta theme-color #071030
│   ├── public/
│   │   ├── manifest.webmanifest      # display: standalone, icons (inline SVG / tiny PNG)
│   │   └── sw.js                     # Hand-rolled ~1.5 KB cache-first SW (no Workbox bloat)
│   ├── src/
│   │   ├── main.tsx                  # Strict mount, SW registration, offline detector
│   │   ├── App.tsx                   # 4-icon grid (<6s flow) + DIGIPIN badge + sms: fallback
│   │   ├── codec/
│   │   │   ├── smsFrame.ts           # Mirrors services/codec/sms_codec.py (2G-TXT 38B, CR 80B)
│   │   │   ├── digipin.ts            # Lightweight client DIGIPIN encoder (matches spec v1)
│   │   │   └── commitHash.ts         # WebCrypto SHA-256 Mode B (salt_64b in sessionStorage only)
│   │   ├── components/
│   │   │   ├── FourIconTriage.tsx    # M2/H0/B1/U1 large 64×64px touch targets (Odia + EN)
│   │   │   ├── SmsLaunchButton.tsx   # <a href="sms:+91... ?body=RS2 ..."> zero-data trigger
│   │   │   ├── OptionalVoiceHook.tsx # F-13 Bhashini online-only hook (auto-hidden when offline)
│   │   │   └── ReceiptCard.tsx       # Displays p24 commit ref + MV Act s.134A reassurance
│   │   ├── i18n/
│   │   │   ├── en.json               # Tiny static dictionary (~1.2 KB)
│   │   │   └── or.json               # Odia Unicode strings (~2.4 KB, no runtime library!)
│   │   └── styles/
│   │       └── pwa.css               # Tailwind v4 @theme subset (no unused utilities)
│   └── vite.config.ts                # Manual size-budget plugin fails build if >50 KB gzip
│
└── web/                              # 3-View Ops Console (Dispatch, PMAM Desk, Police SI)
    ├── index.html
    ├── public/
    │   └── tiles/                    # Offline corridor GeoJSON (NH-143 Sundargarh, NH-16 Khordha)
    ├── src/
    │   ├── main.tsx
    │   ├── App.tsx                   # Role-gated shell + Demo Scenario Switcher (MVP only)
    │   ├── router.tsx                # Hash/History lightweight routing (no heavy SPA router)
    │   ├── api/
    │   │   ├── client.ts             # Typed fetch wrapper generated from api/openapi.yaml
    │   │   ├── types.ts              # Synced from packages/schemas/ (API-01..API-12)
    │   │   └── mockAdapter.ts        # Offline demo fixture replay when VITE_OFFLINE_DEMO=1
    │   ├── state/
    │   │   ├── incidentStore.ts      # React 19 useReducer + Context store (no Redux bloat)
    │   │   ├── clockStore.ts         # Shared monotonic ticker (90s/180s ACK, 24h/48h eDAR)
    │   │   └── prefsStore.ts         # Locale (en/or), high-contrast toggle, reduced-motion
    │   ├── views/
    │   │   ├── DispatchRaceView.tsx  # F-11: Split-screen Blind Nearest vs RAHAT-SETU map
    │   │   ├── PmamDeskView.tsx      # F-06/F-10/F-08: 1-tap ACK, 4h pulse, 2s drop-off modal
    │   │   ├── PoliceSlaView.tsx     # F-09/F-14: 24h/48h countdown, T-6h nudge, audit chain
    │   │   └── AttackDemoDrawer.tsx  # F-04 live tamper check (hijack/replay/6th-PIN block)
    │   ├── components/
    │   │   ├── CorridorMap.tsx       # MapLibre GL 4.x lazy chunk + offline GeoJSON fallback
    │   │   ├── EtdcBreakdownCard.tsx # Shows Drive + CT Q + 2nd Xfer + Admin + skip_reason
    │   │   ├── FhirBundleModal.tsx   # Preview/download NRCeS FHIR R4 + eDAR + TMS 2.0 JSON
    │   │   ├── FamilySmsCard.tsx     # F-15 Odia care-location SMS preview
    │   │   ├── HashChainBadge.tsx    # F-14 client-side integrity indicator
    │   │   └── StatusBanner.tsx      # Logistics-only disclaimer + SIMULATED_SEED ribbon
    │   ├── hooks/
    │   │   ├── usePolling.ts         # Visibility-aware polling (MVP) / SSE hook (v1)
    │   │   └── useCountdown.ts       # Skew-corrected server-timestamp countdown
    │   ├── lib/
    │   │   └── format.ts             # IST timestamps, INR Lakh/Crore, DIGIPIN hyphenator
    │   └── styles/
    │       └── index.css             # Tailwind CSS v4.3.5 @theme CoERS palette & fonts
    └── vite.config.ts
```

---

## 3. Routing & Role Views

Use a zero-dependency pathname/hash router (`router.tsx`) so offline `file://`/static-host previews work seamlessly without server rewrite rules:

| Route | App | Role (`E-09`) | Primary Features | MVP vs v1 |
|---|---|---|---|---|
| `/` | `field-pwa` | `P-01` / `Rakshak` / `P-03` | `F-01`, `F-02`, `F-03`, `F-04` (`Mode B`), `F-13` | MVP local + QR install (v1 at dhabas/tolls) |
| `/dispatch` | `web` | `CAD_108` (`P-03`) | `F-05`, `F-11` Split-Screen Race, `F-04` Reveal trigger | MVP live race; v1 live OSRM/CAD feed |
| `/pmam` | `web` | `PMAM` (`P-04`) / `ER_MD` (`P-05`) | `F-06` ACK (`90s`/`180s`), `API-05` 4h pulse, `F-07`, `F-08`, `F-10` | MVP Desk UI; v1 PMAM SSO + WhatsApp/IVR |
| `/police` | `web` | `POLICE_SI` (`P-06`) | `F-09` `24h/48h` SLA clock, `T-6h` `SL` preview, `F-14` Audit trail | MVP SI Console; v1 PS SSO + DLT SMS |
| `/verify` | `web` | Auditor / Demo Judge | `API-10` Hash-chain verify, Attack-Demo Drawer, `F-12` sim chart viewer | MVP (judge PoC); v1 NHM/SHAS audit role |

**Navigation Invariant:** Switching views in the MVP demo preserves the active `incident_id` in URL query (`?inc=OD-SNG-26-08841`) so the 2:00 demo clickthrough transitions smoothly across Dispatch → PMAM → Police without re-typing IDs. In `v1 (production)`, each role accesses only its own RBAC-scoped route via OIDC SSO.

---

## 4. State Management & Data Fetching

### 4.1 Why No Redux / Zustand / React Query in MVP
- **Constraint:** `field-pwa` must stay **`<50 KB` gzipped**; adding `@tanstack/react-query` (~13 KB) + `zustand` + `react-router` blows ~40% of the entire emergency budget.
- **Ops Console (`apps/web`):** React `19.3.1` built-in `useReducer`, `useContext`, `useOptimistic` (for instant 1-tap `ACCEPT` feedback while `API-04` persists), and `AbortController`-backed `fetch` in `api/client.ts` keep state deterministic and inspectable.

### 4.2 Server Sync & Freshness
| Endpoint | Cadence (MVP) | Cadence (v1) | Staleness Behaviour |
|---|---|---|---|
| `GET /v2/hospitals` (`API-11`) | Poll every `15s` (paused if tab hidden) | SSE push + `30s` fallback | Show `STALE (>4h)` amber pill when `last_pulse_at` age > 4h |
| `POST /v2/routing/etdc` (`API-03`) | On incident load / pulse change | Event-driven via CAD WebSocket | Freeze previous ranking with `"Offline snapshot"` banner |
| `POST /v2/hospitals/{id}/ack` (`API-04`) | `useOptimistic` + `Idempotency-Key` | Same + SMS `AK` webhook convergence | Reconcile against server `offer.status`; never double-ACK |
| `GET /v2/audit/{id}/timeline` (`API-10`) | On-demand + after state mutation | Same | Client displays `CHAIN_VALID` / `TAMPER_DETECTED` badge |

### 4.3 Idempotency & Retry Rules
- Every mutating request (`API-01`, `API-04`, `API-05`, `API-06`, `API-07`, `API-08`) attaches `Idempotency-Key: crypto.randomUUID()` generated **once per user action** (reused across retries so double-taps on flaky 2G/3G never create duplicate incidents or burn `reveal_tries`).
- `API-06` (`/reveal`) **never** auto-retries on `4xx` because failed attempts increment `reveal_tries` toward the hard cap of `5` (`LOCKED`).
- Exponential backoff only for `502`/`503`/network errors on idempotent reads/writes (`1s → 2s → 4s`, max 3 tries).

---

## 5. Offline-First & PWA Design (`F-03`)

```mermaid
flowchart LR
    U["Tap 4 Icons (<6s)"] --> SW["Cache-First SW (sw.js)"]
    SW --> Q["IndexedDB Outbox (pending_commits)"]
    Q -->|"Online (HTTPS)"| API["POST /v2/incidents/commit (Mode B)"]
    Q -->|"Offline / 2G Only"| SMS["sms: URI -> 38B 2G-TXT Frame"]
    SMS --> OS["OS SMS App queues until 2G bar"]
    OS --> GW["DLT Gateway -> API-02 /v2/sms/inbound"]
```

- **Pre-Cache Manifest (`apps/field-pwa/public/sw.js`):** Caches `/`, `/index.html`, `/assets/index-*.js`, `/assets/index-*.css`, `/manifest.webmanifest`, and inline SVG icons on `install`. Versioned cache key `rahat-pwa-v0.1.0` deletes stale caches on `activate`.
- **Zero-Data Fallback:** If `navigator.onLine === false` OR `fetch` exceeds `4,000 ms`, the primary CTA morphs immediately into `<a href="sms:+91XXXXXXXXXX?body=RS2%20...">` carrying the exact `38 B` ASCII `2G-TXT` payload (zero raw `MSISDN` needed — telecom header supplies it to the gateway).
- **Local Salt Safety (`Mode B`):** Client generates 64-byte CSPRNG salt (`crypto.getRandomValues`), computes `SHA-256`, stores only the preimage temporarily in `sessionStorage` (cleared after reveal or tab close), and **never** writes raw helper phone numbers to `localStorage` or Service Worker logs.
- **Offline Ops Console (`apps/web`, Rule 03):** Setting `VITE_OFFLINE_DEMO=1` routes `api/client.ts` to bundled Sundargarh/Khordha GeoJSON corridor vectors + local FastAPI (`http://localhost:8000`) with zero external map-tile URL calls. Judges running offline from a fresh clone see identical races, charts, and JSON exports.

---

## 6. Styling, Typography & Accessibility Basics

- **Tailwind CSS `4.3.5` `@theme` tokens** (`apps/web/src/styles/index.css`):
  - `--color-navy-950: #071030` (CoERS highway header / dark mode canvas)
  - `--color-navy-800: #1E3A8A` (primary brand surface)
  - `--color-amber-500: #F59E0B` (Safety Amber road-marking CTA / warning / `AMBER` SLA)
  - `--color-cyan-500: #06B6D4` (`RAHAT-SETU` optimal route line)
  - `--color-canvas: #F8FAFC` (light operational canvas, high outdoor legibility)
  - `--color-danger: #DC2626` (`RED` SLA / `108` transfer-ban reject / `TAMPER_DETECTED`)
- **Typography:** `Bahnschrift` (highway signage display headings, fallback `DIN Alternate, system-ui`) · `Segoe UI` (UI body, fallback `system-ui`) · `Consolas` (`DIGIPIN`, `commit_hash`, `RS2|...` frames, fallback `ui-monospace`) · `Nirmala UI` / `Noto Sans Oriya` (Odia script).
- **Touch & Readability:** Minimum `48×48 px` hit targets (`64×64 px` on the 4-icon PWA grid), WCAG `2.2 AA` contrast `≥ 4.5:1` (`≥ 3:1` large text), `prefers-reduced-motion` disables pulsing SLA animations. Full rules live in [DESIGN_SYSTEM](../02-design/DESIGN_SYSTEM.md) and [ACCESSIBILITY](../02-design/ACCESSIBILITY.md).

---

## 7. Performance Budget

*(Detailed budgets and test plans in [PERFORMANCE](PERFORMANCE.md).)*

| Metric | `apps/field-pwa` (TARGET) | `apps/web` (TARGET) | Enforcement |
|---|---:|---:|---|
| Total pre-cached transfer (gzip) | **`<50 KB`** | `<350 KB` shell (excl. lazy MapLibre) | Custom Vite build check fails CI |
| Largest single JS chunk (gzip) | `<28 KB` | `<180 KB` (MapLibre split chunk) | Rollup `chunkSizeWarningLimit` |
| Initial render on 2G/Slow 3G | `<2.5 s` warm / `<6 s` cold | `<4.0 s` LAN / Desk 4G | Playwright throttled profile |
| 4-tap emergency completion time | **`<6.0 s`** (`R-06` fallback) | N/A | Manual stopwatch + E2E test |
| Runtime fonts fetched externally | **`0 KB`** (system stacks only) | **`0 KB`** (zero Google Fonts CDN!) | CI grep check for external font URLs |

---

## 8. Component Patterns & Error Boundaries

1. **Co-located View State & Pure Presentational Cards:** `EtdcBreakdownCard.tsx`, `HashChainBadge.tsx`, and `StatusBanner.tsx` accept immutable typed props only — no embedded `fetch()`, easy to snapshot-test in Vitest.
2. **Data-Provenance Ribbon (`StatusBanner.tsx`):** Whenever any facility record has `data_source === "SIMULATED_SEED"`, render a persistent, non-dismissible amber pill: `SIMULATED_SEED (CT/ICU illustrative — coords verified)`.
3. **Map Failure Fallback:** `CorridorMap.tsx` wraps MapLibre GL in a React Error Boundary. If WebGL is unavailable (headless VM, old desk PC), it degrades cleanly to an inline SVG corridor diagram (NH-143: Rajamunda → Lahunipara → Rourkela; NH-16: Khordha → Bhubaneswar) preserving every `ETDC` number and skip label.
4. **No `dangerouslySetInnerHTML`:** All Odia SMS previews, `skip_reason` strings, and `FHIR R4` JSON views render as escaped React text nodes inside `<pre>` blocks.
5. **Typed OpenAPI Contract:** Run `npm run gen:api` (via `openapi-typescript`) whenever `api/openapi.yaml` changes so `apps/web/src/api/types.ts` never drifts from `API-01..API-12`.
