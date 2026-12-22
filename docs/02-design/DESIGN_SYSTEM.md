# DESIGN_SYSTEM — CoERS IIT-M Visual DNA (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Anuj Pethe (UX & Frontend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [UI_SPEC](UI_SPEC.md) · [ACCESSIBILITY](ACCESSIBILITY.md) · [LOCALIZATION](LOCALIZATION.md) · [FRONTEND](../03-engineering/FRONTEND.md)

---

## 1. Design Principles (Jony Ive Restraint for Emergency Ops)

1. **Zero-Waste Clarity Under Adrenaline:** Every pixel answers one question per persona (`SKIP` vs `GO` for EMTs, `ACCEPT` vs `DECLINE` for PMAM, `AUTHENTICATE` vs `HOLD` for SI). No decorative glassmorphism, no spinning widgets during a resuscitation window.
2. **One Truth, Never Two Numbers:** `DIGIPIN`, `ETDC` minutes, and `24h/48h` countdowns use monospace tabular numerals (`Consolas`) so eyes scan deltas (`146m` vs `81m`) without mental arithmetic.
3. **Glanceable Hierarchy (3-Second Rule):** High-contrast CoERS Deep Navy (`#071030`) command surfaces frame calm Slate Canvas (`#F8FAFC`) operational cards — reserving Amber (`#F59E0B`) and Red (`#B91C1C`) strictly for urgency, stale flags, or `108` transfer-ban warnings.
4. **Degrade Gracefully, Never Go Blank:** On 2G/offline devices, drop maps and web fonts first; keep the 4 large SVG icons, Odia labels (`Nirmala UI` system font), and `sms:` trigger inside a `<50 KB` gzipped PWA (`F-03`).
5. **Radical Honesty (`Rule 02` + `CDSCO` Non-MDSW):** Visually separate **verified facts** from **bystander-reported flags** (`UNVERIFIED REPORT`) and **seeded demo data** (`SIMULATED_SEED` ribbon).

---

## 2. Colour Tokens (Official CoERS IIT-M Palette + Verified WCAG Contrast)

All contrast ratios below were **computed programmatically** against W3C WCAG relative luminance. Note the two critical guardrails discovered in audit: **Cyan (`#06B6D4`) and Amber (`#F59E0B`) pass AAA on `#071030` dark navy, but FAIL on `#F8FAFC` light surfaces** — always use the darkened light-mode text equivalents (`#0E7490`, `#B45309`).

### Core Brand & Surface Tokens
| Token | Hex | Role | Dark Contrast (`on #071030`) | Light Contrast (`on #F8FAFC`) |
|---|---|---|---|---|
| `--rs-navy-950` | **`#071030`** | CoERS Deep Navy — Top bar, Race dark frame, primary dark text/button fill | — (bg) | **17.83:1** (AAA) |
| `--rs-blue-900` | **`#1E3A8A`** | CoERS Royal Navy — Section headers, secondary nav, primary card accent | — | **9.90:1** (AAA) |
| `--rs-blue-600` | **`#2563EB`** | CoERS Primary Action — CTAs, active tabs, `RAHAT-SETU` route polyline | — | **4.94:1** (AA) · white on fill **5.17:1** |
| `--rs-cyan-500` | **`#06B6D4`** | CoERS Signal Cyan — Active pulse ring, dark-mode data highlight | **7.68:1** (AAA) | 2.32:1 (**icon/border only!**) |
| `--rs-cyan-700` | `#0E7490` | Accessible Cyan Text (light mode substitute) | — | **5.12:1** (AA) |
| `--rs-amber-500` | **`#F59E0B`** | CoERS Warning Amber — `STALE >4h`, `AMBER 24h`, `SIMULATED_SEED` badge fill | **8.69:1** (AAA) | 2.05:1 (**pill bg w/ `#071030` text = 8.69:1!**) |
| `--rs-amber-700` | `#B45309` | Accessible Amber Text (light mode substitute) | — | **4.80:1** (AA) |
| `--rs-slate-50` | **`#F8FAFC`** | Light App Canvas — Operational desks & forms | **17.83:1** (AAA) | — (bg) |
| `--rs-slate-800` | **`#1E293B`** | Primary Body Text (light mode) | — | **13.98:1** (AAA) |
| `--rs-slate-500` | **`#64748B`** | Muted Metadata / Captions (≥14px on `#FFFFFF` = 4.76:1) | — | **4.55:1** (AA borderline; prefer `#475569` in glare!) |
| `--rs-slate-600` | `#475569` | High-glare secondary label (recommended rural/ambulance) | — | **7.24:1** (AAA) |

### Semantic Status Tokens
| Status | Fill Hex | Text-on-Fill / Text-on-`#F8FAFC` | Verified Ratio | Usage |
|---|---|---|---|---|
| **Critical / Trap / `RED 48h`** | `#B91C1C` | `#FFFFFF` on fill / `#DC2626` on `#F8FAFC` | **6.47:1** / **4.62:1** | `NO_CT_108_TRANSFER_TRAP`, `LV:RED`, `REVEAL_LOCKED` |
| **Ready / `ACK` / Verified** | `#047857` | `#FFFFFF` on fill / `#047857` on `#F8FAFC` | **5.48:1** (avoid `#059669` text: 3.60:1!) | `ACCEPTED`, `CT:Y`, `chain_valid: true`, `AUTHENTICATED` |
| **Warning / `STALE >4h` / `SIMULATED_SEED`** | `#F59E0B` | `#071030` on pill / `#B45309` text on light | **8.69:1** / **4.80:1** | `STALE` pulse, `AMBER 24h`, `T-6h`, `SIMULATED_SEED` |
| **Live Telemetry / Info** | `#06B6D4` | `#071030` on pill / `#0E7490` text on light | **7.68:1** / **5.12:1** | `DIGIPIN` chip, `FHIR R4` badge, `OFFERED` |
| **Dark-Mode Secondary Text** | `#CBD5E1` | `#CBD5E1` on `#071030` (muted `#94A3B8`) | **12.56:1** (**7.27:1**) | Race console legend, frame inspector |

### Tailwind CSS `4.3.5` CSS-First `@theme` Block
```css
@import "tailwindcss";

@theme {
  /* Official CoERS IIT-M Brand Tokens */
  --color-coers-navy: #071030;
  --color-coers-royal: #1e3a8a;
  --color-coers-blue: #2563eb;
  --color-coers-cyan: #06b6d4;
  --color-coers-cyan-text: #0e7490;
  --color-coers-amber: #f59e0b;
  --color-coers-amber-text: #b45309;
  --color-coers-surface: #f8fafc;
  --color-coers-ink: #1e293b;
  --color-coers-muted: #64748b;
  --color-coers-muted-strong: #475569;

  /* Semantic Trauma Ops Tokens */
  --color-status-red: #b91c1c;
  --color-status-green: #047857;
  --color-status-dark-muted: #94a3b8;

  /* Typography */
  --font-display: "Bahnschrift", "Segoe UI", system-ui, sans-serif;
  --font-sans: "Segoe UI", "Nirmala UI", "Noto Sans Oriya", "Noto Sans Devanagari", system-ui, sans-serif;
  --font-mono: "Consolas", "Cascadia Mono", ui-monospace, monospace;
}
```

### Light vs Dark Mode Allocation
- **Dark Mode (`#071030` base):** Default for **View 1 (`F-11` Dispatch Race Map)** and **View 4 (Frame/Crypto Inspector)** — high-contrast theater for projection screens & low-light ambulance cabs.
- **Light Mode (`#F8FAFC` base, `#071030` header):** Default for **View 2 (`P-04` `Arogya Mitra` Desk)**, **View 3 (`P-06` Police SI `eDAR` Board)**, and **View 5 (`F-03` Daylight Field PWA)** — crisp legibility under bright hospital tube lights & midday NH-143 sunlight.

---

## 3. Typography (Indic-First & Zero-Download PWA Budget)

| Role | Font Stack | Size / Weight / Line-Height | Tracking | Usage |
|---|---|---|---|---|
| **Display / Hero KPI** | `Bahnschrift`, `Segoe UI`, system-ui | `32–44px` / SemiBold–Bold / `1.1` | `-0.02em` | Race delta (`-65m`), SLA countdown headers |
| **Section Title** | `Bahnschrift`, `Segoe UI`, system-ui | `20–24px` / SemiBold / `1.25` | `-0.01em` | Desk card headers, modal titles |
| **Body UI (EN)** | `Segoe UI`, system-ui | `14–16px` / Regular (400) / `1.5` | `0` | Forms, banners, table cells |
| **Body UI (Odia/Hindi)** | **`Nirmala UI`**, `Noto Sans Oriya`, `Noto Sans Devanagari` | `15–17px` / Regular (400) / **`1.65`** | `0` | Prevents Odia vowel-sign (*matra*) clipping (`ି`, `ୁ`, `ୃ`) |
| **Wire / Crypto / `DIGIPIN`** | **`Consolas`**, ui-monospace | `13–15px` / Medium (500) / `1.4`, `tabular-nums` | `0.02em` | `2M2-KC6-K2TM`, `80B CR` frame, `SHA-256`, `HH:MM:SS` |
| **Micro Label / Badge** | `Segoe UI`, system-ui | `12px` min / SemiBold (600) / `1.2` | `0.04em` uppercase | `CT:Y`, `SIMULATED_SEED`, `LV:RED` *(never below 12px!)* |

*Zero-Download PWA Budget (`F-03`):* Never ship web-font `.woff2` files inside the Field PWA (would exceed `<50 KB`!). Rely cleanly on OS-bundled `Nirmala UI` (Windows), `Noto Sans Oriya` (Android/Linux), and system monospace.

---

## 4. Spacing, Elevation, Borders & Breakpoints

- **Grid:** 4 px base unit (`4, 8, 12, 16, 24, 32, 48 px`). Cards use `16px` padding (mobile) / `20–24px` (desktop). Minimum gutter between emergency buttons: **`12px`** (prevents fat-finger mis-taps in moving `108` cabs!).
- **Touch Targets:** Standard console buttons ≥`44×44 px`; Field PWA 4-icon buttons **`≥56×56 px`** (recommended `140×110 px` grid tiles on phone!).
- **Border Radius:** `6px` badges/inputs · `10px` cards · `12px` primary buttons · `9999px` status pills only.
- **Elevation:** Flat 1px `#CBD5E1` borders (light) or `#1E3A8A` borders (dark). Single subtle shadow for modals/overlays only (`0 8px 24px rgba(7, 16, 48, 0.28)`).
- **Breakpoints:** `360px` (budget Android PWA) · `768px` (ambulance tablet) · `1280px` (PS/PMAM desktop) · `1440px+` (projection demo race).

---

## 5. Core Component Inventory

| Component | Variants / States | Key Rules |
|---|---|---|
| **Top Status Bar** | Dark `#071030` | Houses `RAHAT-SETU v2.1`, active view switcher, `or / hi / en` toggle, and mandatory **`SIMULATED_SEED`** pill (`#F59E0B` bg, `#071030` ink) when `FF_SIMULATED_SEED_BADGE=true`. |
| **Action Button** | Primary (`#2563EB`), Accept (`#047857`), Decline/Trap (`#B91C1C`), Secondary (outline) | Loading shows spinner + disabled lock (prevents double-submit); never icon-only without visible text label. |
| **4-Icon Field Tile (`F-03`)** | Unselected / Selected (`#2563EB` border + check) | 1 inline SVG (`≤1.2 KB`), Odia + short EN label, non-diagnostic copy (`2W Crash · M2`, `No Helmet · H0`, `Bleed · B1`, `Unresp. · U1`). |
| **Hospital Card** | `RECOMMENDED`, `BACKUP`, `SKIP (NO CT)`, `STALE >4h` | Displays `ETDC` breakdown (`Drive + Q + 2nd Xfer + Admin`) + `skip_reason` pill + freshness age. |
| **SLA Countdown Badge** | `RED 48h`, `AMBER 24h`, `T-6H DUE`, `AUTHENTICATED` | Always `tabular-nums`, updates every 1s, pairs color with icon + text (`!`, `CLOCK`, `CHECK`). |
| **Wire-Frame Terminal** | `CR 80B`, `2G-TXT 38B`, `RV-SMS 32B`, `AK 65B`, `SL 62B` | Displays byte count counter (`80/160 B GSM-7`) + copy button + highlighted PIN-stripped badge. |
| **Audit Chain Pill** | `CHAIN VALID`, `TAMPERED (seq #N)` | Shows truncated `prev_hash`/`payload_hash`, recomputes via `API-10`. |
| **Non-MDSW Notice Strip** | Subtle `#1E3A8A`/light banner | Always reminds viewers: *"Logistics coordination only — not clinical diagnosis (CDSCO Jul 2026)."* |

---

## 6. Iconography & Motion

- **Icons:** Inline Lucide-style stroke icons (`2px` stroke, `24×24` viewBox, zero icon-font downloads) for console; 4 bespoke ultra-minimal `<1.2 KB` SVGs for Field PWA (`motorcycle-crash`, `helmet-off`, `droplet-alert`, `person-prone`).
- **Motion:** Functional only — respects `prefers-reduced-motion: reduce` (disables all pulses/route pans).
  - Route race polyline progression: linear/ease-out synchronized clock (`1×`, `4×`, `10×` demo speed toggle).
  - Urgent `OFFERED` pulse ring on `#06B6D4` / `#F59E0B`: subtle 2s opacity pulse (`0.4 → 1.0`), **never** rapid flashing (>3 Hz seizure ban).
  - Button press / ACK confirmation: `120ms` opacity/scale snap (`0.98 → 1.0`).

---

## 7. Voice & Tone

| Context | Tone | Example (Do) | Avoid (Don't) |
|---|---|---|---|
| **2G Bystander IVR / SMS** | Calm, respectful, zero jargon, reassuring | *"Help dispatched. Your number stays sealed (s.134A). Keep PIN 849217 safe."* | *"Biometric verification pending under MV Act s.162 compliance."* |
| **EMT Routing Order** | Telegraphic, decisive | *"SKIP CHC Lahunipara (No CT). → JP Hospital Rourkela (81m, ACK)."* | *"Consider evaluating alternative tertiary neurological care."* |
| **Pre-Arrival ER Flags** | Strictly non-diagnostic, factual | *"Bystander reported: 2W · No Helmet · Bleed · Unresponsive (unverified)."* | *"Probable Severe TBI / Intracranial Hemorrhage Detected."* |
| **Police `eDAR` Nudge** | Action-first, concise | *"48h clock: 05:59 left. Pre-filled DIGIPIN 2M2-KC6-K2TM ready. Authenticate now."* | *"Reminder: Please comply with your statutory authentication obligation."* |
| **Rule 02 Honest Notice** | Transparent, matter-of-fact | *"SIMULATED_SEED — Live bed/CT counts are synthetic demo values."* | *"Live Real-Time Odisha Trauma Grid"* *(dishonest in MVP!)* |
