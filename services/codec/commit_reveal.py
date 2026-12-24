"""Dual-mode SHA-256 Commit-Reveal & velocity-cap HMAC for Rah-Veer (₹25,000, 5/yr).

Protects MV Act s.134A scene anonymity while preventing:
- Bearer HMAC theft by hospital clerks / SMS forwarders (only H or H[0:24] leaves before reveal)
- Offline 6-digit PIN brute-force (Mode A wraps server pepper K_srv)
- Replay / double-claim (UNIQUE commit_hash + atomic single-use state)
- Online PIN guessing (reveal_tries <= 5 -> LOCKED, HTTP 423)
- Excess annual payouts (msisdn_hmac enforces 5 claims/year without storing plaintext phone numbers)
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets

MAX_REVEAL_TRIES = 5
MAX_CLAIMS_PER_YEAR = 5

# Default DEV-ONLY peppers (overridden via env in production!).
DEFAULT_DEV_K_SRV = os.environ.get(
    "K_SRV_PEPPER_HEX", "dev_only_k_srv_pepper_rahat_setu_2026"
)
DEFAULT_DEV_K_VEL = os.environ.get(
    "K_VEL_HMAC_HEX", "dev_only_k_vel_hmac_rahat_setu_2026"
)


def generate_pin6() -> str:
    """Cryptographically secure 6-digit PIN for 2G keypad bystanders."""
    return f"{secrets.randbelow(1_000_000):06d}"


def generate_salt_hex(n_bytes: int = 8) -> str:
    """64-bit random hex salt for Mode B (repeat Rakshak app)."""
    return secrets.token_hex(n_bytes)


def compute_public_test_vector(
    msisdn: str, lat: float, lon: float, ts_epoch: int, pin6: str
) -> str:
    """Reproducible test vector (OMITS K_srv strictly for independent verification!).

    Matches README & API_SPEC:
    SHA-256('9876543210|21.8832,84.9381|1797961200|849217') -> 396cfedb44971d30c330a335...
    """
    preimage = f"{msisdn}|{lat:.4f},{lon:.4f}|{ts_epoch}|{pin6}"
    return hashlib.sha256(preimage.encode("utf-8")).hexdigest()


def compute_commit_mode_a(
    msisdn: str,
    lat: float,
    lon: float,
    ts_epoch: int,
    pin6: str,
    k_srv: str = DEFAULT_DEV_K_SRV,
) -> str:
    """Production Mode A (2G IVR/SMS): server pepper K_srv blocks offline 6-digit brute-force."""
    preimage = f"{k_srv}|{msisdn}|{lat:.4f},{lon:.4f}|{ts_epoch}|{pin6}"
    return hashlib.sha256(preimage.encode("utf-8")).hexdigest()


def compute_commit_mode_b(
    msisdn: str,
    lat: float,
    lon: float,
    ts_epoch: int,
    salt_hex: str,
) -> str:
    """Mode B (Rakshak/PWA): client keeps 64-bit salt locally; zero server secret needed."""
    preimage = f"{msisdn}|{lat:.4f},{lon:.4f}|{ts_epoch}|{salt_hex}"
    return hashlib.sha256(preimage.encode("utf-8")).hexdigest()


def compute_msisdn_hmac(msisdn: str, k_vel: str = DEFAULT_DEV_K_VEL) -> str:
    """Keyed HMAC for enforcing Rah-Veer 5/year cap without persisting plaintext MSISDN."""
    cleaned = "".join(ch for ch in msisdn if ch.isdigit())[-10:]
    return hmac.new(
        k_vel.encode("utf-8"), cleaned.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def verify_constant_time(expected_hex: str, candidate_hex: str) -> bool:
    return hmac.compare_digest(expected_hex.lower(), candidate_hex.lower())


def mask_msisdn(msisdn: str) -> str:
    """Return non-PII masked representation for logs/audit (Rule 02 / R-11)."""
    digits = "".join(ch for ch in msisdn if ch.isdigit())
    return f"******{digits[-4:]}" if len(digits) >= 4 else "******"
