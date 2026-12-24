"""Compact GSM-7 ASCII (<160B / <160 septets) wire codec for RAHAT-SETU v2.1 (RS2).

Every frame stays pure ASCII so Odia stays in IVR audio or Unicode DLT alerts,
avoiding the 70-char UCS-2 SMS split. Pipe '|' occupies 2 septets in GSM 03.38
extended table (0x1B 0x40), so we measure BOTH ASCII bytes AND true septets.
"""

from __future__ import annotations

from dataclasses import dataclass

# GSM 03.38 extended table characters that require an escape prefix (2 septets each)
_GSM7_EXTENDED = frozenset("^{}\\[~]|€")
_GSM7_SINGLE_LIMIT = 160
PROTOCOL_PREFIX = "RS2"


def ascii_bytes(frame: str) -> int:
    return len(frame.encode("ascii"))


def gsm7_septets(frame: str) -> int:
    """Count true GSM 03.38 septets (pipe '|' = 2 septets)."""
    frame.encode("ascii")  # enforce ASCII-only
    return sum(2 if ch in _GSM7_EXTENDED else 1 for ch in frame)


def _check_single_sms(frame: str) -> str:
    b = ascii_bytes(frame)
    s = gsm7_septets(frame)
    if b > _GSM7_SINGLE_LIMIT or s > _GSM7_SINGLE_LIMIT:
        raise ValueError(f"Frame exceeds single SMS limit: {b} B, {s} septets")
    return frame


@dataclass(frozen=True)
class NonDiagFlags:
    """Compact non-diagnostic logistics flags (outside CDSCO/MD/GD/MDSW/01/2026)."""

    moi: str = "M2"  # M1=1W/Ped, M2=2W-Heavy/Truck, M3=4W, M4=Multi/Other
    helmet: str = "H0"  # H0=No/Unknown, H1=Yes
    bleeding: str = "B1"  # B0=No/Minor, B1=Heavy reported
    unresponsive: str = "U1"  # U0=Alert/Talking, U1=Unresponsive reported

    def is_severe_trigger(self) -> bool:
        """Deterministic logistics gate (NOT a clinical diagnosis)."""
        return (
            self.unresponsive == "U1"
            or self.bleeding == "B1"
            or (self.moi == "M2" and self.helmet == "H0")
        )

    def to_tokens(self) -> list[str]:
        return [self.moi, self.helmet, self.bleeding, self.unresponsive]


def encode_cr(
    commit_prefix24: str,
    lat: float,
    lon: float,
    digipin10: str,
    flags: NonDiagFlags,
    ts_epoch: int,
) -> str:
    """CR frame (App/GW -> Core): 80 B ASCII / 89 GSM-7 septets."""
    dp = digipin10.replace("-", "").upper()
    frame = (
        f"{PROTOCOL_PREFIX}|CR|{commit_prefix24.lower()[:24]}|"
        f"{lat:.4f},{lon:.4f}|{dp}|"
        f"{flags.moi}|{flags.helmet}|{flags.bleeding}|{flags.unresponsive}|T{ts_epoch:x}"
    )
    return _check_single_sms(frame)


def encode_2g_txt(lat: float, lon: float, flags: NonDiagFlags, pin6: str) -> str:
    """2G-TXT frame (Keypad -> Gateway ONLY): 38 B ASCII / 38 GSM-7 septets.

    Gateway strips raw `pin6` immediately in memory after computing peppered SHA-256.
    """
    frame = (
        f"{PROTOCOL_PREFIX} {lat:.4f} {lon:.4f} "
        f"{flags.moi} {flags.helmet} {flags.bleeding} {flags.unresponsive} {pin6}"
    )
    return _check_single_sms(frame)


def parse_2g_txt(raw_sms: str) -> dict:
    """Parse keypad SMS (`RS2 <lat> <lon> M2 H0 B1 U1 <pin6>`)."""
    parts = raw_sms.strip().split()
    if len(parts) != 8 or parts[0].upper() != PROTOCOL_PREFIX:
        raise ValueError(
            "Invalid 2G-TXT format; expected: RS2 <lat> <lon> M# H# B# U# <6-digit PIN>"
        )
    lat, lon = float(parts[1]), float(parts[2])
    flags = NonDiagFlags(
        moi=parts[3].upper(),
        helmet=parts[4].upper(),
        bleeding=parts[5].upper(),
        unresponsive=parts[6].upper(),
    )
    pin6 = parts[7]
    if not (len(pin6) == 6 and pin6.isdigit()):
        raise ValueError("PIN must be exactly 6 numeric digits")
    return {"lat": lat, "lon": lon, "flags": flags, "pin6": pin6}


def encode_rv_sms(incident_id: str, pin6: str, status: str = "OK") -> str:
    """RV-SMS fallback frame (EMT -> Core): 32 B ASCII / 36 GSM-7 septets (NO plaintext MSISDN)."""
    return _check_single_sms(f"{PROTOCOL_PREFIX}|RV|{incident_id}|{pin6}|{status}")


def encode_ak(
    incident_id: str,
    hospital_id: str,
    ct_ok: bool,
    icu_free: int,
    ot_ok: bool,
    gjay_ok: bool,
    pmrahat_ok: bool,
    ts_epoch: int,
) -> str:
    """AK frame (Arogya Mitra PMAM -> Core): 65 B ASCII / 74 GSM-7 septets."""
    yn = lambda b: "Y" if b else "N"  # noqa: E731
    frame = (
        f"{PROTOCOL_PREFIX}|AK|{incident_id}|{hospital_id}|"
        f"CT:{yn(ct_ok)}|IC:{max(0, min(99, icu_free))}|"
        f"OT:{yn(ot_ok)}|GJ:{yn(gjay_ok)}|PK:{yn(pmrahat_ok)}|T{ts_epoch:x}"
    )
    return _check_single_sms(frame)


def encode_sl(
    incident_id: str,
    ps_code: str,
    tier: str,
    rem_hours: int,
    edar_state: str = "PEND",
    auth_flag: int = 1,
) -> str:
    """SL nudge frame (Core -> Police SI): 62 B ASCII / 69 GSM-7 septets."""
    frame = (
        f"{PROTOCOL_PREFIX}|SL|{incident_id}|PS:{ps_code[:4].upper()}|"
        f"LV:{tier.upper()}|REM:{rem_hours:02d}H|EDAR:{edar_state[:4].upper()}|AUTH:{auth_flag}"
    )
    return _check_single_sms(frame)


def build_sms_uri(destination: str, body: str) -> str:
    """Build native `sms:` URI (no DLT required for citizen-initiated P2A SMS)."""
    from urllib.parse import quote

    _check_single_sms(body)
    return f"sms:{destination}?body={quote(body, safe='')}"


def frame_metrics(frame: str) -> dict:
    return {
        "frame": frame,
        "ascii_bytes": ascii_bytes(frame),
        "gsm7_septets": gsm7_septets(frame),
        "single_sms_ok": ascii_bytes(frame) <= _GSM7_SINGLE_LIMIT
        and gsm7_septets(frame) <= _GSM7_SINGLE_LIMIT,
    }
