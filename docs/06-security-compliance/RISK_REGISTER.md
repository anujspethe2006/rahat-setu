# RISK_REGISTER — RAHAT-SETU v2.1 (Munger Pre-Mortem & `R-01..R-12`)

> Project: **RAHAT-SETU v2.1** · Owner: **Rishabh Shah (Lead)** · Status: **Draft v1.0** · Last updated: **2026-12-23**  
> Related: [PROJECT_BRIEF](../00-overview/PROJECT_BRIEF.md) · [THREAT_MODEL](THREAT_MODEL.md) · [COMPLIANCE](COMPLIANCE.md) · [MEDICAL_DEVICE](MEDICAL_DEVICE.md) · [RUNBOOK](../05-ops/RUNBOOK.md)

---

## 1. Charlie Munger Pre-Mortem ("Invert, Always Invert")

> **Imagine it is December 2027, and the Odisha Sundargarh/Khordha pilot was quietly shut down after 6 months.** *What killed it?*
>
> 1. **Stale Data Death Spiral:** At 02:00 IST on NH-143, `Arogya Mitra` stopped tapping the 4h pulse because shift handovers broke — an ambulance bypassed a clinic only to hit a **broken CT scanner** at the destination. Trust died in one viral news story (`R-01`).
> 2. **Private Hospital Passive Sabotage:** Two GJAY private hospitals hated complex uninsured-looking crash victims arriving at 01:00 IST, so clerks toggled `CT:DOWN` or demanded gate deposits anyway (`R-03`, `R-07`).
> 3. **Police Paperwork Bottleneck:** `eDAR` packets piled up at rural police stations; `48h` clocks lapsed un-authenticated, hospitals stopped getting Days 2–7 `PM-RAHAT` payouts, and finance directors refused new admissions (`R-10`).
> 4. **Regulatory Ambush:** One over-eager slide boasted *"AI predicts TBI severity"* — a CDSCO/journalist inquiry flagged unapproved Class B/C **MDSW** (`R-05`).
> 5. **Fraud / Trust Collapse:** Either a staged fake crash drained `Rah-Veer` funds (`R-04`), OR a carrier SMS log leaked a Good Samaritan's phone number and police summoned him twice — bystanders stopped calling (`R-11`).
> 6. **Self-Inflicted Hackathon Overrun:** We burned 30 hours tuning noisy Odia ASR instead of shipping the offline demo (`R-12`, `R-06`).

Every single risk `R-01..R-12` below directly neutralizes one of those failure modes!

---

## 2. Risk Matrix Heatmap (`Likelihood × Impact`)

```mermaid
flowchart TB
  subgraph Grid["Likelihood (Low→High) vs Impact (Med→Critical)"]
    direction LR
    C1["HIGH × CRITICAL<br/>R-01 · R-03 · R-07 · R-10"]
    C2["MED × CRITICAL<br/>R-04 · R-05 · R-11"]
    C3["HIGH × HIGH<br/>R-02 · R-06 · R-09 · R-12"]
    C4["MED × MED/HIGH<br/>R-08"]
  end
```

---

## 3. Complete Risk Register (`R-01..R-12` — Exact `PROJECT_BRIEF` IDs)

| ID | Risk | Category | Likelihood | Impact | Score | Early-Warning Trigger | Mitigation | Contingency / Fallback | Owner | Status |
|---|---|---|---|---|---:|---|---|---|---|---|
| **R-01** | **Stale hospital CT/ICU flag at 2 AM** | Ops / Safety | High | Critical | **20** | `>25%` CT hospitals `pulse_age > 4h` (`StaleHospitalWave`) | **4h TTL freshness decay** (`F-06`) + **10s automated Exotel voice confirm** + paramedic arrival check (`F-10`); Rule 02 sweep @ `0%/20%/40%` stale rates | Show yellow `STALE — CALL FIRST` badge; prefer freshly ACKed Backup #2 | Anuj / Ops | **Active — Mitigated in design** |
| **R-02** | **Zero-bar forest / ghat dead zone** *(e.g. Koida/Koraput)* | Tech / Field | High | High | **16** | Dropped trigger retries; corridor cell-coverage maps | Native `sms:` URI queues frame locally until 2G bar returns; `<50 KB` pre-cached PWA (`F-03`) | Phase-2 **`BIPAD-MESH`** 865 MHz LoRa milepost (`F-18`, Won't for MVP) | Suraj | **Accepted (Honest limit)** |
| **R-03** | **Private hospital `CT:DOWN` gaming** | Market / Ethics | High | Critical | **20** | Single GJAY hospital `DECLINE` / `CT:DOWN > 3×` peer avg | Every `DECLINE` & paramedic check (`E-06`) logged immutably → **monthly NHM/SHAS GJAY empanelment audit** | Automatic escalation dossier to SHAS Odisha; spot CDMO check (`Playbook 5`) | Rishabh | **Active — Mitigated via governance** |
| **R-04** | **Staged / collusive `Rah-Veer` claim** | Security / Fraud | Medium | Critical | **15** | `reveal` mismatch spike or cluster of claims from 1 `msisdn_hmac` | **3-party quorum** (helper + ER intake + police `eDAR`) + **`msisdn_hmac` `5/yr` cap** + Commit-Reveal (`F-04`) | Manual **DEC review** w/ hospital MLC & CCTV corroboration (`Playbook 4`) | Rishabh | **Active — Mitigated** |
| **R-05** | **`CDSCO` scope creep** *(phrasing sounds diagnostic)* | Legal / Regulatory | Medium | Critical | **15** | Any PR/slide mentioning diagnosis, prediction, or clinical triage | Lock intended-use strictly to **logistics routing** (`CDSCO/MD/GD/MDSW/01/2026`); automated CI **`mdsw-copy-guard`** + `API-12` flag | Legal halt & copy strip before publish; see [MEDICAL_DEVICE.md](MEDICAL_DEVICE.md) | Rishabh | **Controlled** |
| **R-06** | **Noisy highway Odia ASR** (`~15–45%` WER) | AI / UX | High | High | **16** | `asr_icon_override_rate > 60%` or p95 `> 6s` | `M-02` Bhashini strictly **optional online-only** (`F-13`, `FF_BHASHINI_ASR=false` default) | **4-tap icon PWA (`<6s`)** & DTMF keys `1/2/3` work with zero ASR | Suraj | **Controlled** |
| **R-07** | **Hospital gate refusal despite active map** | Ops / Legal | High | Critical | **20** | `API-07` `turned_away = true` logged | Instant reroute to Backup #2 (`Playbook 5`) + immutable `E-06` audit + **`CGRMS 14555`** auto-report path | SHAS show-cause notice under **10 Dec 2026 SOP** | Anuj / SHAS | **Active — Honest limit + audit** |
| **R-08** | **SMS / IVR DLT wallet drain (flood / DoS)** | Security / Cost | Medium | High | **12** | `rahat_sms_daily_spend_inr > 75%` cap or DLR fail `>15%` | Operator rate limit + token bucket + **ASCII GSM-7 `<160 B` only** (`-50%` segments vs Unicode!) | Shed non-critical `FF_FAMILY_SMS`, keep `CR`/`AK`/`SL` priority (`Playbook 2`) | Rishabh | **Controlled** |
| **R-09** | **Real Odisha hospital data gaps** *(e.g. Sundargarh `622/394` Assembly reply vs `902/521` 2024 reconciliation)* | Data / Pilot | High | High | **16** | Missing CT/ICU status or mismatched district crash totals | Seed top 15–25 real Sundargarh/Khordha sites from OSM Overpass + SHAS; **clearly badge live CT/ICU as `SIMULATED_SEED`** | Reconcile CDMO + `eDAR` ground truth in Week 1 of 90-day pilot before live dispatch | Suraj | **Open — Tracked** |
| **R-10** | **Police `eDAR` staffing bottleneck** | Ops / Adoption | High | Critical | **20** | `>5` RED cases `<6h` left (`EdarT6hBacklog`) | Pre-filled `DIGIPIN` + `lat/lon` + `TMS 2.0` row cuts work to **~2 min**; **`T-6h` `SL` SMS nudge** (`F-09`) | Escalate `T-2h` CC to SDPO; offline signed bundle protects hospital payout (`Playbook 7`) | Rishabh | **Active — Mitigated** |
| **R-11** | **2G SMSC gateway logging raw `PIN_6`** | Privacy / Security | Medium | Critical | **15** | `pii-log-guard` alert or carrier log audit finding | Gateway computes peppered `SHA-256` **in RAM and immediately strips PIN**; TLS desk primary for `API-06`; zero MSISDN in `RV-SMS` | Steer repeat rescuers to **`Mode B` (`Rakshak` PWA)**; rotate `K_srv` (`Playbook 8`) | Rishabh | **Controlled** |
| **R-12** | **Hackathon clock overrun (`~95h` left → 26 Dec)** | Project / Delivery | High | High | **16** | Feature slip past H54 (`25 Dec PM`) or failing offline check | **Strict cut list:** drop `F-13` (Bhashini) & `F-16` (`NAADI-108`) first; **freeze MVP at H72 (`26 Dec 00:00 IST`)** | Ship rock-solid offline core + `N=1,000` sim + submit by **21:00 IST** (3h buffer!) | All (Lead) | **Active — Time-boxed** |

---

## 4. Review Cadence

- **Hackathon (23–26 Dec 2026):** Check `R-12`, `R-05`, `R-09` at every 12h checkpoint (H12, H24, H48, H72).
- **90-Day Pilot:** Bi-weekly risk review chaired by Project Lead + District SHAS/Police Nodal; track top 4 operational risks (`R-01`, `R-03`, `R-07`, `R-10`) via live [OBSERVABILITY](../05-ops/OBSERVABILITY.md) dashboard metrics.
- **State Scale:** Quarterly formal re-rating tied to NHM audit & annual STQC renewal.
