# `guidelines.md` — Shipping Guide, RBAC Accounts & 2:00 Demo Video Script

> **Team Savyasachi:** Rishabh Shah (Lead) · Suraj Saggam · Anuj Pethe  
> **Hackathon:** Road Safety Innovation Challenge & Hackathon 2027 (IIT Madras CoERS × PanIIT Odisha)  
> **Deadline:** **26 Dec 2026, 11:59 PM IST** *(target upload: **21:00 IST**)*  
> **Theme:** Theme 03 — Emergency Care That Saves Crash Victims  
> **Official Video Rule:** **Max 2:00 (`20s` real problem · `70s` working solution · `30s` impact & next steps)** — everything shown MUST run from this repo (**Rule 03**).

---

## Part 1 — Architecture & Shipping Runbook

### What Ships Today (Zero Fake Boot Data)
- **Public Landing Page (`/`):** Architectural `#F6F5FF` / `#2448BF` editorial portal with live Leaflet + OpenStreetMap corridor map (Sundargarh `NH-143` & Khordha `NH-16`), real `OSRM` highway polylines, verified MoRTH 2025 statistics, scroll-linked 4-role pipeline, and frosted floating quick-dock.
- **Zero-Login Emergency Helper (`/helper` view):** **Zero login credentials required** (honouring `MV Act s.134A`). Auto-GPS or one-tap district fallback, 2–3 icon taps, bilingual **Odia / English**, optional Leaflet pin drop, returns real CT-ready hospital + `DIGIPIN` + private 6-digit `Rah-Veer` PIN + native `sms:112` & `tel:112` links.
- **Standalone Offline Field PWA (`/pwa/`):** Vanilla TypeScript (**`4.59 KB` gzipped** — 11× under the `50 KB` ceiling), zero React runtime, service worker cached for 2G repeat volunteers. Posts to `POST /v2/public/helper/alert`.
- **RBAC Institutional Portal (`/login` → scoped dashboards):** Password-protected with stdlib **`scrypt` salted hashes**, **`HS256` JWT Bearer tokens**, brute-force lockout (**5 failed attempts → 60s lock**), and strict **`401`/`403` role, hospital-ID, and police-station isolation**. No plaintext passwords exist in frontend HTML or JS bundles.
- **Clean Boot State:** Fresh boot seeds **107 curated real OpenStreetMap hospitals (`osm_id` verified)** + **3 public health reference anchors** (`CHCLAHN`, `RGHKL01`, `AIIMSB1` if missing from `amenity=hospital`) = **110 facilities** — and **0 fake crash incidents**.

> **Honest Institutional Boundary (`Rule 02`):** Hospital locations (`osm_id`) and highway polylines (`OSRM`) are real. Initial CT/ICU readiness flags are marked `capacity_verified = false` until updated by authenticated `Arogya Mitra` desks via `POST /v2/hospitals/{id}/pulse`. Live government write APIs (`eDAR`, `TMS 2.0`, `108` CAD, `TRAI DLT` SMS, `PFMS`) require institutional MoUs and currently run behind clean local adapters.

### Prerequisites
- Python **3.11+** (`python --version`)
- Node.js **20+** (`node --version`)

### One-Time Setup (Windows PowerShell 5.1)
```powershell
cd s:\Road-Safety\rahat-setu

# 1. Backend dependencies
python -m pip install -r services/api/requirements.txt

# 2. Run real unit + RBAC security tests (7/7 passing) & N=1,000 Monte Carlo sim
python -m pytest tests/unit tests/security -v
python -m services.sim.sim_benchmark --crashes 1000 --seed 20261223

# 3. Build standalone offline Field PWA (<50 KB gzipped)
cd apps/field-pwa; npm install; npm run build; cd ../..

# 4. Typecheck & build shipping React Ops Console
cd apps/web; npx tsc --noEmit; npm run build; cd ../..
```

### Launch Server (Single Command — Serves Portal + Helper + PWA + API)
```powershell
cd s:\Road-Safety\rahat-setu
python -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000
```
Open:
- **Shipping Portal & Helper:** `http://localhost:8000/`
- **Standalone Offline Mobile Field PWA (`4.59 KB` gzip):** `http://localhost:8000/pwa/`
- **Live OpenAPI 3.1 Docs:** `http://localhost:8000/docs`

### Mobile Testing on Your Real Phone (Same Wi-Fi)
```powershell
python -m uvicorn services.api.app.main:app --host 0.0.0.0 --port 8000
```
Check your PC IPv4 via `ipconfig` and open `http://<YOUR_PC_IP>:8000/` and `http://<YOUR_PC_IP>:8000/pwa/` on Android or iPhone.

---

## Part 2 — RBAC Accounts & Production Provisioning CLI

> [!IMPORTANT]
> **Security Rule:** Passwords are **NEVER** embedded in frontend code. For local evaluation, `db.py` bootstraps 6 initial accounts (when `BOOTSTRAP_DEFAULT_ACCOUNTS=true` and `users_roles` is empty). Before any real deployment, set `BOOTSTRAP_DEFAULT_ACCOUNTS=false` or pass `INIT_*_PASS` + a strong `JWT_SECRET` via environment variables, and rotate accounts with `scripts/bootstrap_accounts.py`.

### Local-Only Initial Accounts (For Evaluation / Testing)

| Role | Email | Initial Local Password | Scope |
|---|---|---|---|
| **State Admin (`ADMIN`)** | `admin@rahat-setu.in` | `RahatAdmin#2026!` | All districts, onboarding approval, audit chain verification |
| **`108` EMRI Control (`EMT_108`)** | `emt@108.odisha.gov.in` | `Odisha108#2026!` | Dispatch queue, live Leaflet + `OSRM` routing, drop-off verification |
| **`Arogya Mitra` Desk (`PMAM_HOSPITAL`)** | `pmam@jphospital.in` | `PmamDesk#2026!` | Scoped strictly to **`JPRKL01`** (JP Hospital, Rourkela) |
| **`Arogya Mitra` Desk (`PMAM_HOSPITAL`)** | `pmam@rghrourkela.in` | `RghDesk#2026!` | Scoped strictly to **`RGHKL01`** (Rourkela Govt Hospital) |
| **Police SI (`POLICE_SI`)** | `si.biswal@odishapolice.gov.in` | `PoliceEdar#2026!` | Scoped strictly to **`LAHN`** (Lahunipara PS) |
| **Police SI (`POLICE_SI`)** | `si.khordha@odishapolice.gov.in` | `KhordhaEdar#2026!` | Scoped strictly to **`KHOR`** (Khordha Town PS) |

### Provisioning / Rotating Accounts via CLI
```powershell
# List all accounts & scopes
python scripts/bootstrap_accounts.py --list

# Create or rotate an institutional account securely
python scripts/bootstrap_accounts.py `
  --email desk@aiimsbhubaneswar.edu.in `
  --name "PMAM AIIMS BBSR" `
  --role PMAM_HOSPITAL `
  --org "AIIMS Bhubaneswar" `
  --hospital AIIMSB1 `
  --district KHR `
  --password "<STRONG_PASSWORD>"
```

New hospitals, `108` crews, or police officers can also click **Request Onboarding** directly on the `/login` page; State Admin approves via `POST /v2/admin/onboarding-requests/{req_id}/approve`.

### Resetting Local Database to Clean Boot (0 Incidents)
```powershell
# Stop uvicorn first, then delete the SQLite WAL files and restart uvicorn:
Remove-Item s:\Road-Safety\rahat-setu\data\rahat_setu.db* -ErrorAction SilentlyContinue
python -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000
```

---

## Part 3 — Step-by-Step Usage Across All Roles

### 1. Public Landing Page (`/`)
- Scroll through the editorial hero (`Newsreader` + `DM Sans` + `JetBrains Mono` on `#F6F5FF` / `#2448BF` cobalt grid), sticky 4-role pipeline, and live **Leaflet + OpenStreetMap** map.
- Toggle **`Sundargarh (NH-143)`** and **`Khordha (NH-16)`** on the map to inspect real `osm_id` hospitals and `OSRM` driving curves.

### 2. Zero-Login Emergency Helper (`Report Crash` — 2–3 Taps)
1. Click **`Report Crash`** (top nav, hero CTA, or floating bottom dock — **no login wall**).
2. Allow GPS or tap **`Sundargarh (NH-143)`** / **`Khordha (NH-16)`** (or tap the Leaflet map to drop a pin).
3. Toggle the condition icons (e.g., `2W + Truck`, `Heavy Bleeding`, `Unresponsive`, `No Helmet`). Switch **`ଓଡ଼ିଆ` / `EN`** anytime.
4. Click **`Send Emergency Alert Now`** → receives:
   - Real Case ID (e.g., `OD-SNG-26-00001`) + **4m × 4m `DIGIPIN`**
   - Recommended **CT/ICU-ready real OSM hospital** + modeled `ETDC`
   - **Private 6-digit `Rah-Veer` PIN** (write it down! Never stored in DB or audit log)
   - Native **`sms:112`** (`<160 B` GSM-7 ASCII) and **`tel:112`** fallbacks

### 3. `108` EMRI Control (`emt@108.odisha.gov.in`)
- View live incident queue (created by Helper alerts — zero fake pre-loaded crashes).
- Select an incident → inspect the **real Leaflet + `OSRM` highway polyline** comparing **Blind Nearest (red)** vs **`RAHAT-SETU` CT-Ready Pick (green)**.
- Toggle **`Dry 1.0×` / `Rain 0.8×` / `Monsoon 0.6×`** to watch `ETDC` update live across all corridor hospitals.
- Submit the 2-second **Drop-Off Verification** (`Admitted & CT Worked` vs `Turned Away → SHAS 14555`).

### 4. `Arogya Mitra` Hospital Desk (`pmam@jphospital.in`)
- Scoped strictly to **`JPRKL01`** (attempting to ACK another hospital returns **`403`**!).
- Toggle live capacity (`READY` / `CT_DOWN` / `FULL` + ICU free count) and click **`ACCEPT`** / **`DECLINE`**.
- **Anti-Hijack `Rah-Veer` Verification:**
  - Test **`Hash Hijack (403)`** (insider clerk copying public commit hash) → **blocked `403 HIJACK_BLOCKED`!**
  - Enter caller phone `0000000000` (or the actual caller phone used) + the private 6-digit PIN from Step 2 → **`VERIFIED`** once, replay attempts return **`409`!**

### 5. Police SI `eDAR` (`si.biswal@odishapolice.gov.in`)
- Scoped strictly to **`LAHN`** (Lahunipara PS) — Khordha cases return **`403 WRONG_POLICE_STATION`**.
- Monitor the live ticking **`48h` (RED) / `24h` (AMBER)** `PM-RAHAT` countdown clock.
- Click **`Authenticate eDAR`** (2-min check unlocking Days 2–7 ₹1.5L cashless care) and **`Export FHIR R4`** (NRCeS `FHIR R4` + `eDAR` + `TMS 2.0` JSON with zero `commit_hash` in clinical FHIR!).

### 6. State Oversight Admin (`admin@rahat-setu.in`)
- Verify the tamper-evident **SHA-256 Audit Chain (`VALID ✓`)**.
- Review live KPIs (`110` real OSM/ref hospitals, active incidents, authenticated `eDAR`, verified `Rah-Veer` claims, SHAS escalations).
- Approve pending **Onboarding Requests** and inspect the **`N=1,000` Monte Carlo sweep table** loaded from `data/sim_results.json`.

---

## Part 4 — Exact 2:00 Demo Video Script (`20s / 70s / 30s`)

### Recording Setup
- **Recorder:** OBS Studio or Windows Snipping Tool (`Win+Shift+R`) at **1920×1080, 30 fps, MP4 (H.264)**.
- **Pre-flight:** Start with a clean DB (`0` incidents), server running on `http://localhost:8000/`, Chrome at `100%` zoom, clean bookmarks bar, captions enabled (`CapCut` or `DaVinci Resolve`).
- Keep accounts in a private notepad off-screen (never show plaintext passwords inside the repo frontend!).

### Shot-by-Shot Script (Total = **1:58**, safely ≤ 2:00)

| Time | Segment | On-Screen Action | Voiceover (~285 words) |
|---|---|---|---|
| **0:00–0:20** | **First 20s: The Problem** | Scroll the **`RAHAT-SETU` Landing Page** hero + real Leaflet **Sundargarh NH-143** map showing red blind path vs green CT-ready corridor. | *"11:10 PM on NH-143 in Odisha. A bike hits a coal truck — the rider is unresponsive. Odisha's crash severity hit 50.7 in 2025, 38% deadlier than India's average. On December 10, 2026, Odisha let 108 ambulances enter private hospitals — but barred secondary transfers. Taking him to the nearest clinic with no CT scan traps him. We built **RAHAT-SETU** to make the first door the right door."* |
| **0:20–0:36** | **70s Live Demo (A: Zero-Login Helper)** | Click **`Report Crash`** → tap `Sundargarh` → toggle icons (briefly switch `ଓଡ଼ିଆ`) → click **`Send Emergency Alert Now`**. | *"A bystander needs zero login and zero app download. Three taps on our mobile flow — or a 38-byte 2G SMS — pins the exact 4-meter DIGIPIN, keeps zero Aadhaar at the scene, and returns a private 6-digit PIN plus a native 112 fallback."* |
| **0:36–0:54** | **B: Real OSM/OSRM 108 Control** | Sign into **`108 EMRI Control`** → show live **Leaflet + OSRM highway polyline** for the new case → toggle **`Monsoon 0.6×`**. | *"Authenticated 108 dispatchers see the real OpenStreetMap hospital network and OSRM road route — skipping clinics with no CT scan, picking a ready tertiary hospital, and recalculating live for monsoon speeds."* |
| **0:54–1:14** | **C: Scoped Arogya Mitra + Anti-Hijack** | Sign into **`Arogya Mitra` (`JPRKL01`)** → tap **`ACCEPT`** → click **`Hash Hijack (403)`** (blocked!) → enter real PIN → **`VERIFIED`**. | *"Alerts land at Odisha's already-mandated 24×7 Arogya Mitra desk with strict role-based isolation. If a corrupt clerk copies the public receipt hash to steal the ₹25,000 Rah-Veer reward, it's blocked with 403. Only the bystander's secret PIN reveals once."* |
| **1:14–1:30** | **D: Police SI 48h Clock + Admin Proof** | Sign into **`Police SI` (`LAHN`)** → show `48h` clock → **`Authenticate eDAR`** + **`Export FHIR R4`** → flash **`Admin Oversight`** audit chain `VALID ✓`. | *"Police get a pre-filled eDAR record with a live 48-hour PM-RAHAT clock unlocking ₹1.5 lakh cashless care, clean NRCeS FHIR R4 export, and a tamper-evident SHA-256 audit chain."* |
| **1:30–2:00** | **Last 30s: Impact, Honesty & Next Steps** | Show **`N=1,000` Monte Carlo table** in Admin Oversight → finish on Pitch Deck **Slide 10 Team Savyasachi**. | *"Across 1,000 simulated Odisha crashes — clearly labeled synthetic, not a clinical trial — severe transfer traps fall from 72.5% to 0.5% even with 20% stale hospital data. Every limit is disclosed honestly: zero-bar ghats, noisy Odia ASR, and MoU-gated govt APIs. Just ₹3.56 lakh per district pilot — break-even is half a life a year. We're Team Savyasachi, ready for a 90-day Sundargarh and Khordha pilot."* |

### Pre-Upload Checklist (Before 26 Dec 2026, 21:00 IST)
- [ ] Video duration verified **`≤ 2:00`** (check properties).
- [ ] Uploaded to Google Drive → **Anyone with the link → Viewer** (verify in Incognito!).
- [ ] Repo ZIP of **`s:\Road-Safety\rahat-setu\`** only (exclude `node_modules/`, `data/*.db*`, `.git/`) uploaded to Google Drive + Viewer verified in Incognito!
- [ ] Both Google Drive URLs pasted into `README.md` Section 7.
- [ ] Pitch Deck (`10 slides`, `<50 MB`) + Idea Submission uploaded on Unstop + confirmation screenshot saved.
