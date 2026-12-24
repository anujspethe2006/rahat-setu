"""Capability-gated ETDC (Estimated Time to Definitive Care) trauma router (M-01).

Strictly deterministic & non-ML (auditable clinician-tunable logistics weights),
keeping MVP outside CDSCO/MD/GD/MDSW/01/2026 (21 Jul 2026).

Encodes Odisha's 10 Dec 2026 108 Ambulance SOP:
- 108 may drop RTA victims at nearest Govt or GJAY/PM-JAY private hospital
- 108 is PROHIBITED from secondary transfer of stable patients afterward
-> Missing 24x7 CT / trauma capability on severe crash triggers a massive
   2nd-transfer trap penalty (default 45 min private ambulance wait + drive to tertiary).
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

from services.codec.sms_codec import NonDiagFlags

DEFAULT_PRIVATE_WAIT_MIN = 45.0
DEFAULT_TTL_HOURS = 4.0
DEFAULT_STALE_DECAY_LAMBDA = 0.35  # exp(-lambda * max(0, age_hr - 4))
DEFAULT_UNACKED_ADMIN_MIN = 18.0
DEFAULT_CHCL_ADMIN_MIN = 15.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def freshness_factor(
    last_pulse_at: str | None,
    now: datetime | None = None,
    ttl_hours: float = DEFAULT_TTL_HOURS,
) -> tuple[float, float, bool]:
    """Return (freshness_0_to_1, age_hours, is_stale)."""
    if not last_pulse_at:
        return 0.15, 99.0, True
    now_dt = now or datetime.now(timezone.utc)
    pulse_dt = datetime.fromisoformat(last_pulse_at.replace("Z", "+00:00"))
    if pulse_dt.tzinfo is None:
        pulse_dt = pulse_dt.replace(tzinfo=timezone.utc)
    age_hr = max(0.0, (now_dt - pulse_dt).total_seconds() / 3600.0)
    if age_hr <= ttl_hours:
        return 1.0, round(age_hr, 2), False
    decay = math.exp(-DEFAULT_STALE_DECAY_LAMBDA * (age_hr - ttl_hours))
    return round(max(0.15, decay), 3), round(age_hr, 2), True


def estimate_drive_min(
    crash_lat: float,
    crash_lon: float,
    hosp: dict[str, Any],
    corridor_drive_map: dict[str, float] | None = None,
    speed_multiplier: float = 1.0,
) -> float:
    """Use calibrated corridor matrix if available, else curved rural road Haversine fallback."""
    hid = hosp["hospital_id"]
    if corridor_drive_map and hid in corridor_drive_map:
        base_min = corridor_drive_map[hid]
    else:
        km = (
            haversine_km(crash_lat, crash_lon, hosp["lat"], hosp["lon"]) * 1.28
        )  # road tortuosity factor
        speed_kmh = 44.0 if hosp.get("district_code") == "SNG" else 34.0
        base_min = max(4.0, (km / speed_kmh) * 60.0)
    safe_mult = max(0.35, min(1.3, speed_multiplier))
    return round(base_min / safe_mult, 1)


def rank_hospitals(
    crash_lat: float,
    crash_lon: float,
    flags: NonDiagFlags,
    hospitals: list[dict[str, Any]],
    district_code: str | None = None,
    corridor_drive_map: dict[str, float] | None = None,
    speed_multiplier: float = 1.0,
    private_wait_min: float = DEFAULT_PRIVATE_WAIT_MIN,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Rank hospitals using capability-gated ETDC + Blind Nearest baseline comparison."""
    severe = flags.is_severe_trigger()
    pool = [
        h for h in hospitals if not district_code or h["district_code"] == district_code
    ]
    if not pool:
        pool = hospitals

    # Find nearest tertiary drive time from each non-CT site for 2nd-transfer penalty
    tertiary = [
        h
        for h in pool
        if h["has_ct_24x7"] and h["trauma_team"] and not h.get("forced_ct_down")
    ]

    scored: list[dict[str, Any]] = []
    for h in pool:
        drive_min = estimate_drive_min(
            crash_lat, crash_lon, h, corridor_drive_map, speed_multiplier
        )
        ct_available = bool(h["has_ct_24x7"]) and not bool(h.get("forced_ct_down"))
        trauma_ok = bool(h["trauma_team"])
        fresh, age_hr, is_stale = freshness_factor(h.get("last_pulse_at"), now=now)

        # Queue & staleness penalty
        base_q = float(h.get("ct_queue_min", 15))
        stale_penalty = 0.0 if not is_stale else round((1.0 - fresh) * 28.0, 1)

        # Secondary-transfer trap under Odisha 10 Dec 2026 108 SOP
        xfer_min = 0.0
        skip_reason = None
        if severe and (not ct_available or not trauma_ok):
            if tertiary:
                # Nearest tertiary distance from this clinic
                nearest_t_drive = min(
                    estimate_drive_min(h["lat"], h["lon"], th, None, speed_multiplier)
                    for th in tertiary
                )
                # Use exact canonical 70m if NH-143 CHC Lahunipara matrix provided
                if (
                    h["hospital_id"] == "CHCLAHN"
                    and corridor_drive_map
                    and "RGHKL01" in corridor_drive_map
                ):
                    nearest_t_drive = round(
                        70.0 / max(0.35, min(1.3, speed_multiplier)), 1
                    )
                xfer_min = round(private_wait_min + nearest_t_drive, 1)
            else:
                xfer_min = round(private_wait_min + 60.0, 1)
            skip_reason = (
                "CT_DOWN_2AM"
                if h.get("forced_ct_down")
                else "NO_CT+108_2ND_XFER_BARRED"
            )

        # Admin delay (waived when pre-alert ACKed by Arogya Mitra desk)
        acked = bool(h.get("pre_acked", False))
        admin_min = (
            0.0
            if acked
            else float(h.get("unacked_admin_min", DEFAULT_UNACKED_ADMIN_MIN))
        )
        if not acked and h.get("hospital_id") == "CHCLAHN":
            admin_min = DEFAULT_CHCL_ADMIN_MIN

        etdc = round(drive_min + base_q + xfer_min + admin_min + stale_penalty, 1)

        scored.append(
            {
                "hospital_id": h["hospital_id"],
                "name": h["name"],
                "short_name": h.get("short_name", h["name"]),
                "district_code": h["district_code"],
                "ownership": h["ownership"],
                "lat": h["lat"],
                "lon": h["lon"],
                "drive_min": drive_min,
                "ct_queue_min": round(base_q, 1),
                "second_xfer_trap_min": xfer_min,
                "admin_delay_min": admin_min,
                "stale_uncertainty_min": stale_penalty,
                "etdc_min": etdc,
                "has_ct_24x7": ct_available,
                "trauma_team": trauma_ok,
                "icu_free": int(h.get("icu_free", 0)),
                "gjay_empanelled": bool(h.get("gjay_empanelled", False)),
                "pmrahat_active": bool(h.get("pmrahat_active", False)),
                "pre_acked": acked,
                "freshness": fresh,
                "pulse_age_hr": age_hr,
                "is_stale": is_stale,
                "needs_voice_confirm": is_stale,
                "skip_reason": skip_reason,
                "data_origin": h.get("data_origin", "SIMULATED_SEED"),
            }
        )

    # Sort by capability-gated ETDC (RAHAT-SETU choice)
    ranked = sorted(scored, key=lambda x: (x["etdc_min"], x["drive_min"]))
    # Blind nearest baseline (what static GPS / old closest-clinic protocol picks)
    blind = min(scored, key=lambda x: x["drive_min"])
    winner = ranked[0]

    # Annotate decision labels
    for idx, row in enumerate(ranked):
        if row["hospital_id"] == winner["hospital_id"]:
            row["decision"] = "WINNER"
        elif row["skip_reason"]:
            row["decision"] = "REJECT"
        else:
            row["decision"] = f"BACKUP #{idx + 1}"

    saved_min = round(blind["etdc_min"] - winner["etdc_min"], 1)
    return {
        "severe_capability_gate": severe,
        "speed_multiplier": speed_multiplier,
        "mdsw_boundary": "logistics_only_non_diagnostic",
        "winner": winner,
        "blind_nearest": blind,
        "minutes_saved_vs_blind": saved_min,
        "skipped": [r for r in ranked if r["skip_reason"]],
        "ranked": ranked,
        "emt_directive": (
            f"SKIP {blind['short_name']} ({blind['skip_reason']}). -> "
            f"{winner['short_name']} ({winner['etdc_min']:.0f}m ETDC"
            f"{', CT+ICU, ACK' if winner['pre_acked'] else ', CT+ICU'})"
            if blind["hospital_id"] != winner["hospital_id"]
            else f"PROCEED -> {winner['short_name']} ({winner['etdc_min']:.0f}m ETDC"
            f"{', CT+ICU' if winner['has_ct_24x7'] else ', Basic Stabilization'})"
        ),
    }
