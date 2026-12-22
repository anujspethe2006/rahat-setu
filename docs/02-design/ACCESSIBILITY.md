# ACCESSIBILITY — WCAG 2.2 AA, GIGW 3.0 & Low-Literacy Design (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Anuj Pethe (UX & Frontend Lead, Team Savyasachi)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [DESIGN_SYSTEM](DESIGN_SYSTEM.md) · [UI_SPEC](UI_SPEC.md) · [LOCALIZATION](LOCALIZATION.md) · [COMPLIANCE](../06-security-compliance/COMPLIANCE.md)

---

## 1. Legal & Standards Alignment (India + Global)

| Standard | Legal / Policy Role | RAHAT-SETU Compliance Target |
|---|---|---|
| **RPwD Act, 2016** *(ss. 40, 42, 46, 89)* | Statutory Indian mandate requiring ICT/electronic services to be accessible to persons with disabilities | **MVP + v1:** Screen-reader semantic HTML, keyboard operability, alt text, non-color indicators, audio IVR channel (`F-01`). |
| **GIGW 3.0** *(MeitY / NIC / STQC)* | Mandatory operational baseline for Indian govt portals/apps; officially aligned to **WCAG 2.1 Level AA** | **v1 (STQC gate before state rollout):** Satisfy all four pillars (Quality, Accessibility, Cybersecurity/CERT-In, Lifecycle) plus accessible tagged PDF exports. |
| **WCAG 2.2 Level AA** *(W3C)* | Backward-compatible superset of WCAG 2.1 AA adding focus appearance, dragging alternatives, and mobile target size | **MVP baseline** (testing target ≥2.2 AA automatically satisfies GIGW 3.0's 2.1 AA requirement!). |
| **IS 17802** *(BIS harmonized)* | Indian digital accessibility standard referenced in sector audits | **v1:** Mapped during pre-production accessibility audit ahead of Sundargarh live pilot. |

---

## 2. WCAG 2.2 Level AA Checklist (Critical Criteria)

| WCAG SC | Requirement | How `RAHAT-SETU v2.1` Complies | MVP Status |
|---|---|---|---|
| **1.1.1 Non-text Content** | Text alternatives for icons/SVGs | All 4 PWA SVGs (`F-03`) paired with visible Odia/EN text labels + `aria-label`; decorative map markers `aria-hidden="true"` with table alternative (`View 1` ranked table!). | Planned (verify H54) |
| **1.3.1 Info & Relationships** | Semantic headings, tables, landmarks | `<header>`, `<nav>`, `<main>`, `<section>`, `<table>` with `<th scope="col">` in Views 2–4; no clickable `<div>`s. | Planned |
| **1.4.1 Use of Color** | Never convey state by color alone | `RED 48h` pairs `#B91C1C` with `!` + `RED`; `STALE` pairs `#F59E0B` with clock icon + `STALE`; `CT:Y` pairs `#047857` with `✓` + `WORKING`. | Design locked |
| **1.4.3 Contrast (Minimum)** | ≥4.5:1 normal text, ≥3:1 large/UI | Mathematically verified table in §3 below; light-mode cyan/amber **never** use raw `#06B6D4`/`#F59E0B` as text! | Verified (§3) |
| **1.4.4 Resize Text** | Readable at **200% zoom** without clipping | Relative `rem` sizing, flex-wrap cards, Odia `line-height: 1.65` preventing *matra* collision at 200%. | Planned |
| **1.4.10 Reflow** | No 2D horizontal scroll at `320px` width | Mobile-first `360px` PWA (`F-03`); tables collapse to stacked cards on narrow screens; MapLibre race offers toggleable stacked view `<768px`. | Planned |
| **1.4.11 Non-text Contrast** | ≥3:1 for inputs, borders, icons | Selected tile border `#2563EB` (`4.94:1`), input borders `#475569` (`7.24:1`), focus ring `#06B6D4` on dark (`7.68:1`). | Verified |
| **2.1.1 Keyboard** | 100% operable without mouse | `Tab` order matches visual reading order; `Enter`/`Space` triggers `ACCEPT`, `DECLINE`, `AUTHENTICATE`; `Esc` closes `F-10` modal & returns focus. | Planned |
| **2.2.1 Timing Adjustable** | Warn/handle strict timeouts fairly | `90s` web ACK timer clearly announces fallback to `180s` SMS (`F-06`) — never drops a crash case; `24h/48h` is statutory (`PM-RAHAT`), not UI inactivity expiry! | Design locked |
| **2.3.1 Three Flashes** | No >3 flashes/sec | Urgent pulses use slow 2s opacity sine (`0.5 Hz`), disabled completely under `prefers-reduced-motion: reduce`. | Design locked |
| **2.4.7 / 2.4.11 Focus Visible & Not Obscured** | Clear focus ring, never hidden by sticky header | `3px solid #2563EB` (`outline-offset: 2px`) on light / `3px solid #06B6D4` on dark; `scroll-padding-top: 72px`. | Design locked |
| **2.5.7 Dragging Movements** *(new 2.2)* | Alternative to dragging | RGH queue sensitivity uses radio buttons (`0m / 18m / 38m`), not drag-only slider; map provides keyboard pan/zoom buttons + text table. | Design locked |
| **2.5.8 Target Size (Min)** *(new 2.2)* | ≥24×24 CSS px minimum | Console buttons **`≥44×44 px`**; Field PWA 4-icon tiles **`≥56×56 px`** (140×110 px effective tile!) with `12px` spacing. | Design locked |
| **3.3.1 / 3.3.8 Error ID & Accessible Auth** *(new 2.2)* | Clear errors; no cognitive puzzle auth | PIN entry accepts paste/numeric keypad (`inputmode="numeric"`); errors name exact state (`"PIN incorrect (attempt 2 of 5)"`), zero CAPTCHA! | Design locked |
| **4.1.3 Status Messages** | Dynamic changes read by screen reader | `aria-live="polite"` for pulse updates/toast; `aria-live="assertive"` for incoming trauma offer & `CHAIN TAMPERED` alert. | Planned |

---

## 3. Programmatically Verified Contrast Matrix (CoERS Palette)

Calculated with W3C WCAG 2.x relative luminance (`L = 0.2126R + 0.7152G + 0.0722B`):

| Foreground | Background | Ratio | WCAG Result | Design Rule |
|---|---|---:|---|---|
| `#F8FAFC` | `#071030` | **17.83:1** | **AAA** | Primary dark-mode header & text |
| `#0F172A` | `#F8FAFC` | **17.06:1** | **AAA** | Display numerals on light canvas |
| `#E2E8F0` | `#071030` | **15.13:1** | **AAA** | Dark-mode code/terminal text |
| `#1E293B` | `#F8FAFC` | **13.98:1** | **AAA** | Primary body text (light desks) |
| `#CBD5E1` | `#071030` | **12.56:1** | **AAA** | Dark-mode secondary label |
| `#1E3A8A` | `#F8FAFC` | **9.90:1** | **AAA** | Royal navy headings |
| `#071030` | `#F59E0B` | **8.69:1** | **AAA** | **`SIMULATED_SEED` / `STALE` / `T-6h` pill** |
| `#071030` | `#06B6D4` | **7.68:1** | **AAA** | Cyan pill & dark-mode signal text |
| `#94A3B8` | `#071030` | **7.27:1** | **AAA** | Dark-mode muted timestamps |
| `#475569` | `#F8FAFC` | **7.24:1** | **AAA** | Recommended glare-safe muted text |
| `#FFFFFF` | `#B91C1C` | **6.47:1** | **AA** | Decline / Trap / `LV:RED` button |
| `#FFFFFF` | `#047857` | **5.48:1** | **AA** | Accept / Valid / Verified button |
| `#FFFFFF` | `#2563EB` | **5.17:1** | **AA** | Primary CTA button |
| `#0E7490` | `#F8FAFC` | **5.12:1** | **AA** | Light-mode cyan **text** (replaces `#06B6D4`) |
| `#2563EB` | `#F8FAFC` | **4.94:1** | **AA** | Active links & tabs on light |
| `#B45309` | `#F8FAFC` | **4.80:1** | **AA** | Light-mode amber **text** (replaces `#F59E0B`) |
| `#64748B` | `#FFFFFF` | **4.76:1** | **AA** | Card captions (≥14px) |
| `#64748B` | `#F8FAFC` | **4.55:1** | **AA (tight)** | Use `#475569` instead for small/glare text |
| `#059669` | `#F8FAFC` | **3.60:1** | **FAIL text** | **BANNED** for normal text (use `#047857`!) |
| `#06B6D4` | `#F8FAFC` | **2.32:1** | **FAIL text** | **BANNED** for text (icons/dark-bg only!) |
| `#F59E0B` | `#F8FAFC` | **2.05:1** | **FAIL text** | **BANNED** for text (use `#071030` on `#F59E0B` pill!) |

---

## 4. Low-Literacy, Voice-First & High-Stress Emergency Patterns

Because primary callers (`P-01`) may be Class 8 educated, trembling at midnight, or illiterate in English, **plain-language UI and zero-text fallback** are core engineering requirements, not afterthoughts:

1. **Zero-Reading 2G IVR (`F-01`):** Calm Odia spoken prompts (`1` = bike/head, `2` = bleeding, `3` = unconscious); replays once automatically on silence; accepts DTMF keypresses immediately without waiting for prompt end (*barge-in*).
2. **4-Icon Field PWA (`F-03`):** Pictogram-first grid using universally recognizable silhouettes (`motorcycle`, `no-helmet`, `blood drop`, `person lying down`) paired with short 1–2 word Odia + EN labels; completes in **<6 seconds** with zero typing.
3. **Optional Voice → Mandatory 4-Tap Fallback (`F-13`):** Online Bhashini Odia ASR (`M-02`) helps when hands are steady and quiet, **never** blocks the user; `>3s` timeout or noise flips immediately to icons.
4. **No English Acronyms on Citizen Screens:** Replace `PM-RAHAT` / `eDAR` / `ETDC` / `DIGIPIN` with human Odia phrases in `P-01`/`P-02` SMS cards (e.g., *"ମାଗଣା ଚିକିତ୍ସା ₹1.5 ଲକ୍ଷ"* = Free treatment ₹1.5L, plus exact hospital landmark!).
5. **High-Glare & One-Handed Ambulance Mode:** `56px+` bottom-anchored `SEND` button on `F-03`, `4.8:1–17.8:1` contrast ratios, works smoothly in landscape tablet mount (`P-03`) or portrait budget Android (`360px`).

---

## 5. Screen Reader, Font Scaling & Verification Plan

- **Screen Readers Tested (`v1` gate):** **TalkBack** (Android Chrome — `F-03` PWA), **NVDA** (Windows Chrome/Edge — `P-04` PMAM & `P-06` Police SI desks), **VoiceOver** (spot check). Note: test **Odia TTS voice fallback** (`lang="or"` vs `lang="en-IN"` spans so acronyms like `2M2-KC6-K2TM` are read character-by-character!).
- **Font Scaling:** Verify Views 2–5 at browser **150% and 200%** zoom + Android system font `Largest`. No text overlaps, clipped Odia *matras*, or hidden CTAs.
- **Automated CI Checks (`TESTING.md`):** `@axe-core/playwright` on all 4 console views + PWA, failing CI on any `serious`/`critical` violation; ESLint `jsx-a11y` plugin active on every PR.
- **Human Usability Gate (`v1` pre-pilot):** Run a 5-user field test with real Sundargarh dhaba staff (`P-01`) and 3 `Arogya Mitra` clerks (`P-04`) measuring unassisted completion `<45s` IVR / `<6s` PWA / `<90s` ACK before Day 61 live launch.
