"""Production-style auth & RBAC module (stdlib scrypt + HS256 JWT + login throttling).

Zero extra native dependencies; secrets come from environment (`JWT_SECRET_HEX`).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any

from fastapi import Depends, HTTPException, Request

JWT_SECRET = os.environ.get("JWT_SECRET_HEX", "") or secrets.token_hex(32)
# Stable dev secret ONLY when APP_ENV != production so uvicorn reloads preserve sessions locally
if os.environ.get(
    "APP_ENV", "development"
).lower() != "production" and not os.environ.get("JWT_SECRET_HEX"):
    JWT_SECRET = "rahat-setu-dev-only-override-in-prod-env-64hex-0000000000000000"

JWT_TTL_SECONDS = int(os.environ.get("JWT_TTL_MINUTES", "480")) * 60
MAX_LOGIN_FAILS = 5
LOCKOUT_SECONDS = 60

_LOGIN_FAILS: dict[str, list[float]] = {}


def hash_password(password: str, salt_hex: str | None = None) -> str:
    """Hash password with scrypt (memory-hard KDF) and random 16-byte salt."""
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=16384, r=8, p=1, dklen=32
    )
    return f"scrypt$16384$8$1${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, n_s, r_s, p_s, salt_hex, hash_hex = stored.split("$")
        if algo != "scrypt":
            return False
        dk = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n_s),
            r=int(r_s),
            p=int(p_s),
            dklen=32,
        )
        return hmac.compare_digest(dk.hex(), hash_hex)
    except Exception:
        return False


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(s: str) -> bytes:
    pad = "=" * ((4 - len(s) % 4) % 4)
    return base64.urlsafe_b64decode(s + pad)


def create_jwt(payload: dict[str, Any], ttl_seconds: int = JWT_TTL_SECONDS) -> str:
    now = int(time.time())
    full = {**payload, "iat": now, "exp": now + ttl_seconds}
    header = _b64url(
        json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode(
            "utf-8"
        )
    )
    body = _b64url(json.dumps(full, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header}.{body}".encode("ascii")
    sig = _b64url(
        hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    )
    return f"{header}.{body}.{sig}"


def decode_jwt(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise HTTPException(
            status_code=401,
            detail={"code": "INVALID_TOKEN", "message": "Malformed token."},
        )
    header, body, sig = parts
    signing_input = f"{header}.{body}".encode("ascii")
    expected_sig = _b64url(
        hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    )
    if not hmac.compare_digest(sig, expected_sig):
        raise HTTPException(
            status_code=401,
            detail={"code": "INVALID_TOKEN", "message": "Token signature mismatch."},
        )
    payload = json.loads(_b64url_decode(body).decode("utf-8"))
    if int(payload.get("exp", 0)) < int(time.time()):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "TOKEN_EXPIRED",
                "message": "Session expired — please sign in again.",
            },
        )
    return payload


def check_login_throttle(key: str) -> None:
    now = time.time()
    recent = [t for t in _LOGIN_FAILS.get(key, []) if now - t < LOCKOUT_SECONDS]
    _LOGIN_FAILS[key] = recent
    if len(recent) >= MAX_LOGIN_FAILS:
        raise HTTPException(
            status_code=429,
            detail={
                "code": "TOO_MANY_ATTEMPTS",
                "message": f"Too many failed logins. Wait {LOCKOUT_SECONDS}s and try again.",
            },
        )


def record_login_fail(key: str) -> None:
    _LOGIN_FAILS.setdefault(key, []).append(time.time())


def clear_login_fails(key: str) -> None:
    _LOGIN_FAILS.pop(key, None)


def get_current_user(request: Request) -> dict[str, Any]:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "AUTH_REQUIRED",
                "message": "Sign in with your authorized role account.",
            },
        )
    token = auth[7:].strip()
    return decode_jwt(token)


def require_roles(*allowed_roles: str):
    def _dep(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "FORBIDDEN_ROLE",
                    "message": f"Role '{user.get('role')}' is not authorized for this action (required: {', '.join(allowed_roles)}).",
                },
            )
        return user

    return _dep
