# LOCALIZATION — Multilingual, Indic Script & Bhashini Strategy (`RAHAT-SETU v2.1`)

> Project: **RAHAT-SETU v2.1** · Owner: **Suraj Saggam (AI/ASR & Routing Lead) & Anuj Pethe (UX Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [DESIGN_SYSTEM](DESIGN_SYSTEM.md) · [ACCESSIBILITY](ACCESSIBILITY.md) · [MODELS](../04-ai/MODELS.md) · [UI_SPEC](UI_SPEC.md)

---

## 1. Language Priority List

| Priority | Language (BCP-47) | Script | Primary Personas | Why Required | MVP Status |
|---|---|---|---|---|---|
| **P0** | **Odia (`or`)** | Oriya (`ଓଡ଼ିଆ`) | `P-01`, `P-02`, `P-03`, `P-04`, `P-06` | Official language of Odisha; Sundargarh & Khordha rural bystanders, dhabas, families, and field staff | Core labels, `F-03` 4-icon PWA, `F-15` SMS preview, IVR script, optional `M-02` ASR |
| **P1** | **English (`en-IN`)** | Latin | `P-05`, `P-04`, `P-06`, Judges, CoERS | Clinical/administrative terms (`CT`, `ICU`, `FHIR R4`, `eDAR`, `TMS 2.0`), GSM-7 ASCII `<160B` wire frames, hackathon evaluation | Complete console + API + docs |
| **P1** | **Hindi (`hi`)** | Devanagari (`हिन्दी`) | Interstate truckers/migrants on NH-143/NH-16 (`P-01`, `P-02`) | Heavy Jharkhand/Chhattisgarh/Bihar commercial tipper traffic crossing Sundargarh NH-143 | Core labels, `F-03` icons, `F-15` family SMS template |
| **P2** *(v2)* | **Santali / Sadri / Ho / Kui** *(voice IVR only)* | Ol Chiki / spoken audio | Tribal mining/forest belts (Sundargarh/Koraput/Koida) | Written literacy varies sharply; voice-only IVR (`F-01`) beats written UI for forest corridors | Planned for `v2` district pilots |
| **P2** *(v2+)* | **Tamil, Telugu, Bengali, etc.** | State scripts | Pan-India & BIMSTEC expansion | Reusable i18n JSON bundle swap for `TAEI`/other states | Architecture ready |

> **Wire-Protocol Constraint (`F-01`, `E-08`):** Machine-to-machine SMS frames (`CR=80B`, `2G-TXT=38B`, `RV-SMS=32B`, `AK=65B`, `SL=62B`) are **ALWAYS strictly GSM-7 ASCII**. Switching SMS to Unicode UCS-2 (Odia/Hindi) drops single-segment SMS capacity from **160 chars → 70 chars**! Therefore:
> - **Control frames (`CR`, `2G-TXT`, `RV-SMS`, `AK`, `SL`):** 100% GSM-7 ASCII.
> - **Human family care card (`F-15`):** UCS-2 Odia/Hindi SMS permitted (budgeted up to 2–3 DLT segments max — explicitly capped to control `R-08` SMS cost!).

---

## 2. i18n Framework & Bundle Strategy

- **Console (`Views 1–4`):** Lightweight custom `i18n` dictionary (`react-i18next` or zero-dep typed TS JSON map in `apps/console/src/i18n/{en,or,hi}.json`) with `<html lang={locale}>` dynamically updated for screen readers (`ACCESSIBILITY.md`).
- **Field PWA (`F-03` — `<50 KB` budget!):** **Zero runtime i18n library!** Ship a tiny ~3 KB inline TS constant holding only the ~25 Odia/Hindi/English strings needed for the 4 icons, GPS status, offline CTA, and s.134A receipt card.
- **No Machine-Translated Wire Codes:** Keys like `M2`, `H0`, `B1`, `U1`, `2M2-KC6-K2TM`, `OD-SNG-26-08841`, `CT:Y` stay immutable ASCII across all locales, accompanied by localized explanations.

---

## 3. Bhashini Online (`M-02`) + 4-Tap Offline Fallback (`F-03`)

```mermaid
flowchart TD
    A["User taps 'Voice' in F-03 PWA<br/>(or IVR call in F-01)"] --> B{"Online &<br/>FF_BHASHINI_ASR_ENABLED?"}
    B -->|"No (2G / Offline)"| F["4-Tap Icon Grid (<6s)<br/>or 3-Key DTMF IVR"]
    B -->|"Yes"| C["Bhashini Dhruva API (M-02)<br/>IndicConformer Odia (or)<br/>Timeout: 3000 ms"]
    C -->|"HTTP error / >3s / Low conf"| F
    C -->|"Transcript OK"| D["Rule-Based Normalizer (M-03)<br/>Extract non-diag M/H/B/U tags"]
    D --> E["Pre-highlight matching icons<br/>User confirms in 1 tap (HITL!)"]
```

- **Why Online-Only (`Rule 02` Honesty):** Open `IndicConformer` Odia ASR models run far too large for a `<50 KB` 2G-compatible PWA, and baseline IWSLT-like WER sits around **`~15–45%` under highway/truck/monsoon noise** (`R-06`). Hence:
  1. `M-02` is **strictly optional online enhancement** — never a single point of failure.
  2. Every ASR result requires **1-tap visual confirmation** on the 4-icon grid before dispatch (no silent auto-misrouting!).
  3. **IndicTrans2** (AI4Bharat, offline batch only) may be used *at build time* by Team Savyasachi to draft initial Odia/Hindi UI strings or offline FAQ cards — **never** run live at runtime on unverified emergency strings without human native-speaker review!

---

## 4. Translation Workflow & Quality Control

| Stage | MVP (Hackathon 95.5h) | v1 (90-Day Sundargarh Pilot) |
|---|---|---|
| **Drafting** | Team + curated glossary + optional `IndicTrans2` draft | Same for new strings |
| **Human Native Review** | Mandatory native Odia & Hindi speaker proofread for all **~40 user-facing strings** (especially `F-03`, `F-15`, IVR) | Signed off by **Sundargarh CDMO / Odisha Transport IEC cell** (medical-legal & tone neutrality!) |
| **Safety Lint** | Automated check rejects diagnostic words (`fracture`, `stroke`, `TBI`, `diagnose`, Odia equivalents) in bystander/UI strings (`CDSCO`) | Same CI gate + legal sign-off |
| **SMS Length Check** | Verify UCS-2 Odia family SMS (`F-15`) stays ≤201 chars (≤3 segments) & ASCII frames `<160 B` | DLT template exact-match registration on TRAI portal |
| **Version Control** | `i18n/*.json` in Git with key-parity test (`vitest` fails if any `en` key lacks `or`/`hi`) | Same + Crowdin/PR workflow for post-pilot states |

### Sample Approved Glossary (Core Emergency Phrases)
| Key | English (`en-IN`) | Odia (`or`) | Hindi (`hi`) |
|---|---|---|---|
| `flag.m2` | 2W / Bike Crash | ବାଇକ୍ ଦୁର୍ଘଟଣା | बाइक दुर्घटना |
| `flag.h0` | No Helmet (reported) | ହେଲମେଟ ନାହିଁ | हेलमेट नहीं |
| `flag.b1` | Heavy Bleeding | ଅଧିକ ରକ୍ତସ୍ରାବ | अधिक रक्तस्राव |
| `flag.u1` | Unresponsive | ଅଚେତ ଅଛନ୍ତି | बेहोश हैं |
| `cta.send_sms` | Send 108 Alert (SMS) | 108 ଆଲର୍ଟ ପଠାନ୍ତୁ (SMS) | 108 अलर्ट भेजें (SMS) |
| `s134a.safe` | Your number stays sealed (s.134A) | ଆପଣଙ୍କ ନମ୍ବର ସୁରକ୍ଷିତ (ଧାରା 134A) | आपका नंबर सुरक्षित है (धारा 134A) |
| `cashless.note` | Free treatment up to ₹1.5L (7 days) | ₹1.5 ଲକ୍ଷ ଯାଏଁ ମାଗଣା ଚିକିତ୍ସା (7 ଦିନ) | ₹1.5 लाख तक मुफ़्त इलाज (7 दिन) |

*(Note: Native Odia script strings above must be re-verified by an Odia-speaking reviewer / CDMO IEC officer during **H54–H72** QA and prior to v1 DLT template submission!)*

---

## 5. Script, Font & Rendering Issues

1. **Odia Vowel Signs (*Matras*) & Conjuncts:** Tall ascenders/descenders (`ି`, `ୀ`, `ୁ`, `ୂ`, `ୃ`, conjuncts like `ଦୁର୍ଘଟଣା`, `ରକ୍ତସ୍ରାବ`) clip silently under tight `line-height: 1.1`. **Rule:** enforce `line-height: 1.65` and `padding-block: 4px+` on all buttons/badges containing Odia or Devanagari text.
2. **OS Font Stack (Zero Download Overhead):**
   - Windows (PMAM/Police desks): **`Nirmala UI`** handles both Oriya & Devanagari cleanly.
   - Android / Linux: **`Noto Sans Oriya`** / **`Noto Sans Devanagari`**.
   - Fallback check: verify zero tofu boxes (`□□□`) on headless Playwright Linux runner (install `fonts-noto-core` in CI image!).
3. **Mixed Bidirectional / Script Digits:** Avoid mixing Odia numerals (`୧୦୮`) inside GSM-7 SMS, `DIGIPIN`, or tabular timers — keep **`0–9` Indo-Arabic numerals** for phone numbers (`108`, `14555`, `112`), `DIGIPIN`, PINs, dates, and `₹` figures so emergency dispatchers and callers read identically across scripts.
4. **Input Length Expansion:** Odia/Hindi strings expand **~25–45%** wider than terse English labels; never set fixed pixel button widths (`width: 120px` banned — use `min-width` + `padding-inline`).

---

## 6. Number, Date, Time & Currency (`₹`) Formatting

Always use `Intl.NumberFormat('en-IN')` and `IST (+05:30)` explicitly:

| Category | Rule | Correct Example | Wrong Example |
|---|---|---|---|
| **Indian Numbering** | Lakh/Crore grouping (`##,##,###`) | `5,03,945` accidents · `1,84,769` deaths | `503,945` |
| **Currency (`₹`)** | `₹` prefix, no space; compact `L`/`Cr` only in KPI/headline | `₹25,000` · `₹1.5L` · `₹3,55,644` (`₹3.56L`) · `₹2,398.45 Cr` | `INR 355644`, `$1.5L` |
| **Date** | `DD MMM YYYY` unambiguous (never `MM/DD/YY`) | `10 Dec 2026` · `13 May 2027` | `10/12/26` (ambiguous!) |
| **Time** | 24-hour clock + `IST` tag on cross-system records | `23:10 IST` · `00:35 IST` · `48:00:00` countdown | `11:10` (missing AM/PM) |
| **`DIGIPIN`** | Display hyphenated `XXX-XXX-XXXX`; wire frame unhyphenated 10 chars | Display: `2M2-KC6-K2TM` · Wire: `2M2KC6K2TM` | Lowercase / truncated |
| **Phone Numbers** | Group cleanly for voice readability | `108` · `112` · `14555` · `+91 98765 43210` (synthetic!) | Unspaced 12 digits |
