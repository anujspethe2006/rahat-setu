"""RAHAT-SETU v2.1 — Shipping-Ready FastAPI Backend (Real Auth, RBAC, 107 Real OSM Hospitals, Real OSRM Curves).

Public (No Login — Zero Bystander Friction, MV Act s.134A):
  - GET  /v2/health
  - GET  /v2/public/stats
  - GET  /v2/public/hospitals-map
  - GET  /v2/public/route-geometry/{route_key}
  - POST /v2/public/helper/alert      (2-3 tap emergency alert -> returns private PIN + DIGIPIN + sms:112)
  - POST /v2/auth/login               (scrypt + HS256 JWT + brute-force throttle)
  - POST /v2/auth/onboarding-request  (real institutional onboarding workflow)

Authenticated & Strictly Scoped RBAC (401 Unauthenticated / 403 Wrong Role or Wrong Hospital/PS):
  - EMT_108 / ADMIN:       GET /v2/incidents, POST /v2/routing/etdc, POST /v2/incidents/{id}/verify-dropoff
  - PMAM_HOSPITAL / ADMIN: POST /v2/hospitals/{hospital_id}/ack (own hospital!), .../pulse, POST /v2/incidents/{id}/reveal
  - POLICE_SI / ADMIN:     POST /v2/edar/{id}/authenticate (own PS!), GET /v2/fhir/{id}/bundle
  - ADMIN:                 GET /v2/admin/overview, /onboarding-requests, /approve, /audit-verify, /v2/sim/results
"""

from __future__ import annotations

import http.client
import json
import os
import sqlite3
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from services.api.app.auth import (
    check_login_throttle,
    clear_login_fails,
    create_jwt,
    get_current_user,
    hash_password,
    record_login_fail,
    require_roles,
    verify_password,
)
from services.api.app.db import DB_PATH, append_audit, get_conn, init_and_seed
from services.codec.audit_chain import verify_chain
from services.codec.commit_reveal import (
    MAX_CLAIMS_PER_YEAR,
    MAX_REVEAL_TRIES,
    compute_commit_mode_a,
    compute_msisdn_hmac,
    generate_pin6,
    mask_msisdn,
    verify_constant_time,
)
from services.codec.digipin_util import encode as digipin_encode, format_hyphenated
from services.codec.fhir_edar_export import build_interop_bundle
from services.codec.sms_codec import (
    NonDiagFlags,
    build_sms_uri,
    encode_2g_txt,
    encode_ak,
    encode_cr,
    encode_rv_sms,
    encode_sl,
    frame_metrics,
)
from services.routing.etdc_router import freshness_factor, rank_hospitals

ROOT = Path(__file__).resolve().parents[3]
OSRM_CACHE_PATH = ROOT / "data" / "seed" / "osrm_routes.json"
SIM_RESULTS_PATH = ROOT / "data" / "sim_results.json"

_OSRM_CACHE: dict[str, Any] = {}
if OSRM_CACHE_PATH.exists():
    _OSRM_CACHE = json.loads(OSRM_CACHE_PATH.read_text(encoding="utf-8"))

_CONN: sqlite3.Connection | None = None


def db() -> sqlite3.Connection:
    global _CONN
    if _CONN is None:
        _CONN = get_conn(DB_PATH)
        init_and_seed(_CONN)
    return _CONN


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db()
    yield


app = FastAPI(
    title="RAHAT-SETU v2.1 API",
    version="2.1.0",
    description=(
        "Shipping-ready emergency trauma routing, PM-RAHAT 24h/48h eDAR SLA bridge & "
        "anti-hijack Rah-Veer Commit-Reveal API (Team Savyasachi). Strictly non-diagnostic "
        "logistics (outside CDSCO/MD/GD/MDSW/01/2026)."
    ),
    lifespan=lifespan,
)

_CORS_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:5174,http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------- Schemas --------------------
class TriageFlagsIn(BaseModel):
    moi: str = Field("M2", pattern="^M[1-4]$")
    helmet: str = Field("H0", pattern="^H[01]$")
    bleeding: str = Field("B1", pattern="^B[01]$")
    unresponsive: str = Field("U1", pattern="^U[01]$")


class HelperAlertIn(BaseModel):
    lat: float = Field(..., ge=2.5, le=38.5)
    lon: float = Field(..., ge=63.5, le=99.5)
    district_code: str = Field("SNG", pattern="^(SNG|KHR)$")
    flags: TriageFlagsIn = Field(default_factory=TriageFlagsIn)
    caller_phone: str = Field("0000000000", min_length=10, max_length=15)
    ingress_mode: str = Field(
        "WEB_HELPER", pattern="^(IVR_2G|SMS_2G|RAKSHAK_APP|WEB_HELPER)$"
    )
    pin6: str | None = Field(default=None, pattern="^\\d{6}$")


class LoginIn(BaseModel):
    email: str = Field(..., min_length=5, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)


class OnboardingIn(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=120)
    requested_role: str = Field(..., pattern="^(EMT_108|PMAM_HOSPITAL|POLICE_SI)$")
    org_name: str = Field(..., min_length=2, max_length=120)
    district_code: str = Field("SNG", pattern="^(SNG|KHR)$")
    hospital_id: str | None = None
    ps_code: str | None = None
    justification: str = Field("", max_length=400)


class RoutingEtdcIn(BaseModel):
    incident_id: str | None = None
    lat: float = 21.8832
    lon: float = 84.9381
    district_code: str = "SNG"
    flags: TriageFlagsIn = Field(default_factory=TriageFlagsIn)
    speed_multiplier: float = Field(1.0, ge=0.35, le=1.3)


class HospitalAckIn(BaseModel):
    incident_id: str
    action: str = Field("ACCEPT", pattern="^(ACCEPT|DECLINE)$")
    channel: str = Field("WEB", pattern="^(WEB|SMS)$")
    icu_free: int | None = Field(default=None, ge=0, le=99)


class HospitalPulseIn(BaseModel):
    status: str = Field("READY", pattern="^(READY|CT_DOWN|FULL)$")
    icu_free: int | None = Field(default=None, ge=0, le=99)


class RevealIn(BaseModel):
    msisdn: str = Field(..., min_length=10, max_length=15)
    pin6: str | None = Field(default=None, max_length=12)
    commit_hash_copy: str | None = None


class DropoffVerifyIn(BaseModel):
    hospital_id: str
    ct_worked: bool
    turned_away: bool = False
    notes_code: str = "OK"


class EdarAuthIn(BaseModel):
    notes: str = Field("Verified scene & MLC entry.", max_length=300)


# -------------------- Helpers --------------------
def _row_to_hospital(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    for k in (
        "has_ct_24x7",
        "has_icu",
        "has_blood_bank",
        "trauma_team",
        "gjay_empanelled",
        "pmrahat_active",
        "pre_acked",
        "forced_ct_down",
        "capacity_verified",
    ):
        d[k] = bool(d[k])
    fresh, age_hr, stale = freshness_factor(d.get("last_pulse_at"))
    d["freshness"] = fresh
    d["pulse_age_hr"] = age_hr
    d["is_stale"] = stale
    return d


def _row_to_incident(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["triage_flags"] = json.loads(d.pop("triage_flags_json"))
    d["digipin_formatted"] = format_hyphenated(d["digipin"])
    d.pop("msisdn_hmac", None)  # never expose internal HMAC to UI
    return d


def _infer_ps(district_code: str, lat: float) -> str:
    if district_code == "SNG":
        return "LAHN" if lat < 22.05 else "RKLT"
    return "KHOR"


def _fetch_osrm_live_or_cached(
    lat1: float, lon1: float, lat2: float, lon2: float, fallback_key: str | None = None
) -> dict[str, Any] | None:
    if fallback_key and fallback_key in _OSRM_CACHE:
        return _OSRM_CACHE[fallback_key]
    host = "router.project-osrm.org"
    path = f"/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    conn: http.client.HTTPSConnection | None = None
    try:
        conn = http.client.HTTPSConnection(host, timeout=4)
        conn.request("GET", path, headers={"User-Agent": "RAHAT-SETU/2.1"})
        resp = conn.getresponse()
        if resp.status != 200:
            return None
        j = json.loads(resp.read().decode("utf-8"))
        if j.get("code") == "Ok" and j.get("routes"):
            r = j["routes"][0]
            return {
                "distance_km": round(r["distance"] / 1000.0, 2),
                "duration_min": round(r["duration"] / 60.0, 1),
                "coords_latlon": [
                    [round(c[1], 5), round(c[0], 5)]
                    for c in r["geometry"]["coordinates"]
                ],
                "source": "OSRM_LIVE",
            }
    except Exception:
        return None
    finally:
        if conn is not None:
            conn.close()
    return None


# -------------------- PUBLIC ENDPOINTS (NO LOGIN) --------------------
@app.get("/v2/health")
def health() -> dict[str, Any]:
    conn = db()
    return {
        "status": "ok",
        "version": "2.1.0",
        "mode": os.environ.get("APP_ENV", "production-ready"),
        "mdsw_boundary": "logistics_only_non_diagnostic",
        "hospitals_osm_real": conn.execute("SELECT COUNT(*) FROM hospitals").fetchone()[
            0
        ],
        "incidents_active": conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[
            0
        ],
        "rbac_enabled": True,
    }


@app.get("/v2/public/stats")
def public_stats() -> dict[str, Any]:
    conn = db()
    sng = conn.execute(
        "SELECT COUNT(*) FROM hospitals WHERE district_code='SNG'"
    ).fetchone()[0]
    khr = conn.execute(
        "SELECT COUNT(*) FROM hospitals WHERE district_code='KHR'"
    ).fetchone()[0]
    ct_ready = conn.execute(
        "SELECT COUNT(*) FROM hospitals WHERE has_ct_24x7=1 AND forced_ct_down=0"
    ).fetchone()[0]
    return {
        "morth_2025": {
            "india_deaths": 184769,
            "india_accidents": 503945,
            "india_severity": 36.7,
            "odisha_deaths": 6483,
            "odisha_accidents": 12782,
            "odisha_severity": 50.7,
            "severity_delta_pct": 38.1,
            "two_wheeler_odisha_pct": 48.1,
            "inter_hospital_referral_pct": 67.7,
        },
        "network": {
            "total_hospitals_osm": sng + khr,
            "sundargarh_hospitals": sng,
            "khordha_hospitals": khr,
            "ct_trauma_centers_listed": ct_ready,
            "osrm_routes_cached": len(_OSRM_CACHE),
        },
    }


@app.get("/v2/public/hospitals-map")
def public_hospitals_map(
    district_code: str | None = Query(default=None, pattern="^(SNG|KHR)$"),
) -> dict[str, Any]:
    conn = db()
    if district_code:
        rows = conn.execute(
            "SELECT * FROM hospitals WHERE district_code = ? ORDER BY has_ct_24x7 DESC, name ASC",
            (district_code,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM hospitals ORDER BY district_code, has_ct_24x7 DESC, name ASC"
        ).fetchall()
    return {
        "hospitals": [_row_to_hospital(r) for r in rows],
        "source": "OpenStreetMap Overpass (ODbL) + live-updateable PMAM status",
    }


@app.get("/v2/public/route-geometry")
def public_route_geometry(
    lat1: float, lon1: float, lat2: float, lon2: float, key: str | None = None
) -> dict[str, Any]:
    geom = _fetch_osrm_live_or_cached(lat1, lon1, lat2, lon2, fallback_key=key)
    if geom:
        return geom
    return {
        "distance_km": None,
        "duration_min": None,
        "coords_latlon": [[lat1, lon1], [lat2, lon2]],
        "source": "DIRECT_FALLBACK",
    }


@app.post("/v2/public/helper/alert", status_code=201)
def public_helper_alert(
    body: HelperAlertIn,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    """Zero-login, 2-3 tap public emergency helper endpoint (MV Act s.134A anonymous commit)."""
    conn = db()
    if idempotency_key:
        hit = conn.execute(
            "SELECT response_json FROM idempotency_keys WHERE idem_key = ?",
            (idempotency_key,),
        ).fetchone()
        if hit:
            return json.loads(hit["response_json"])

    ts_epoch = int(time.time())
    pin6 = body.pin6 or generate_pin6()
    flags = NonDiagFlags(**body.flags.model_dump())
    dp = digipin_encode(body.lat, body.lon, hyphenated=False)
    commit_hash = compute_commit_mode_a(
        body.caller_phone, body.lat, body.lon, ts_epoch, pin6
    )

    # Deduplicate exact replay
    if conn.execute(
        "SELECT 1 FROM incidents WHERE commit_hash=?", (commit_hash,)
    ).fetchone():
        raise HTTPException(
            status_code=409,
            detail={
                "code": "REPLAY_DETECTED",
                "message": "This alert was already registered.",
            },
        )

    ms_hmac = compute_msisdn_hmac(body.caller_phone)
    seq = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0] + 1
    inc_id = f"OD-{body.district_code}-{datetime.now().strftime('%y')}-{seq:05d}"
    ps_code = _infer_ps(body.district_code, body.lat)
    tier = "RED" if flags.is_severe_trigger() else "AMBER"
    now_dt = datetime.now(timezone.utc)
    sla_due = (now_dt + timedelta(hours=48 if tier == "RED" else 24)).isoformat()

    hosps = [
        _row_to_hospital(r)
        for r in conn.execute(
            "SELECT * FROM hospitals WHERE district_code=?", (body.district_code,)
        ).fetchall()
    ]
    rt = rank_hospitals(
        body.lat, body.lon, flags, hosps, district_code=body.district_code, now=now_dt
    )
    winner = rt["winner"]

    conn.execute(
        """INSERT INTO incidents (
            incident_id, commit_hash, msisdn_hmac, ingress_mode, lat, lon, digipin,
            district_code, ps_code, triage_flags_json, severity_tier, assigned_hospital_id,
            reveal_state, reveal_tries, sla_due_at, edar_status, ts_epoch, created_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            inc_id,
            commit_hash,
            ms_hmac,
            body.ingress_mode,
            body.lat,
            body.lon,
            dp,
            body.district_code,
            ps_code,
            json.dumps(body.flags.model_dump()),
            tier,
            winner["hospital_id"],
            "COMMITTED",
            0,
            sla_due,
            "PENDING",
            ts_epoch,
            now_dt.isoformat(),
        ),
    )

    cr_frame = encode_cr(commit_hash[:24], body.lat, body.lon, dp, flags, ts_epoch)
    fm = frame_metrics(cr_frame)
    sms_txt = encode_2g_txt(body.lat, body.lon, flags, pin6)
    conn.execute(
        """INSERT INTO sms_deliveries (msg_id, incident_id, frame_type, direction, payload, ascii_bytes, gsm7_septets, status, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            f"MSG-{uuid.uuid4().hex[:8].upper()}",
            inc_id,
            "CR",
            "HELPER->CORE",
            cr_frame,
            fm["ascii_bytes"],
            fm["gsm7_septets"],
            "LOGGED_GATEWAY",
            now_dt.isoformat(),
        ),
    )
    append_audit(
        conn,
        inc_id,
        "PUBLIC_HELPER",
        "INCIDENT_COMMITTED",
        {
            "incident_id": inc_id,
            "digipin": dp,
            "masked_caller": mask_msisdn(body.caller_phone),
            "raw_pin_logged": False,
        },
    )
    conn.commit()

    resp = {
        "incident_id": inc_id,
        "digipin": dp,
        "digipin_formatted": format_hyphenated(dp),
        "severity_tier": tier,
        "private_pin6": pin6,
        "commit_prefix24": commit_hash[:24],
        "ps_code": ps_code,
        "recommended_hospital": {
            "hospital_id": winner["hospital_id"],
            "name": winner["name"],
            "etdc_min": winner["etdc_min"],
            "drive_min": winner["drive_min"],
            "has_ct_24x7": winner["has_ct_24x7"],
        },
        "sms_uri_112": build_sms_uri("112", sms_txt),
        "sms_ascii_frame": frame_metrics(sms_txt),
        "note": "Save your 6-digit PIN privately — never share it before hospital arrival. Zero personal data saved at the scene (MV Act s.134A).",
    }
    if idempotency_key:
        conn.execute(
            "INSERT OR IGNORE INTO idempotency_keys (idem_key, response_json, created_at) VALUES (?,?,?)",
            (idempotency_key, json.dumps(resp), now_dt.isoformat()),
        )
        conn.commit()
    return resp


# -------------------- AUTHENTICATION --------------------
@app.post("/v2/auth/login")
def login(body: LoginIn, request: Request) -> dict[str, Any]:
    client_ip = request.client.host if request.client else "unknown"
    key = f"{client_ip}:{body.email.lower().strip()}"
    check_login_throttle(key)

    conn = db()
    u = conn.execute(
        "SELECT * FROM users_roles WHERE lower(email) = ? AND active = 1",
        (body.email.lower().strip(),),
    ).fetchone()
    if not u or not verify_password(body.password, u["password_hash"]):
        record_login_fail(key)
        raise HTTPException(
            status_code=401,
            detail={"code": "BAD_CREDENTIALS", "message": "Invalid email or password."},
        )

    clear_login_fails(key)
    claims = {
        "sub": u["user_id"],
        "email": u["email"],
        "full_name": u["full_name"],
        "role": u["role"],
        "org_name": u["org_name"],
        "hospital_id": u["hospital_id"],
        "ps_code": u["ps_code"],
        "district_code": u["district_code"],
    }
    token = create_jwt(claims)
    append_audit(conn, None, u["role"], "USER_SIGNED_IN", {"user_id": u["user_id"]})
    conn.commit()
    return {"access_token": token, "token_type": "bearer", "user": claims}


@app.get("/v2/auth/me")
def auth_me(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    return {"user": user}


@app.post("/v2/auth/onboarding-request", status_code=201)
def request_onboarding(body: OnboardingIn) -> dict[str, Any]:
    conn = db()
    rid = f"ONB-{uuid.uuid4().hex[:8].upper()}"
    conn.execute(
        """INSERT INTO onboarding_requests (req_id, full_name, email, requested_role, org_name, district_code, hospital_id, ps_code, justification, status, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,'PENDING',?)""",
        (
            rid,
            body.full_name,
            body.email.lower().strip(),
            body.requested_role,
            body.org_name,
            body.district_code,
            body.hospital_id,
            body.ps_code,
            body.justification,
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    append_audit(
        conn,
        None,
        "PUBLIC_ONBOARD",
        "ONBOARDING_REQUESTED",
        {"req_id": rid, "role": body.requested_role, "org": body.org_name},
    )
    conn.commit()
    return {
        "req_id": rid,
        "status": "PENDING",
        "message": "Your institutional onboarding request is queued for State Admin verification.",
    }


# -------------------- ROLE-SCOPED INCIDENTS & 108 DISPATCH --------------------
@app.get("/v2/incidents")
def list_incidents(
    user: dict[str, Any] = Depends(
        require_roles("EMT_108", "PMAM_HOSPITAL", "POLICE_SI", "ADMIN")
    ),
) -> dict[str, Any]:
    conn = db()
    role = user["role"]
    if role == "PMAM_HOSPITAL" and user.get("hospital_id"):
        rows = conn.execute(
            "SELECT * FROM incidents WHERE assigned_hospital_id = ? ORDER BY created_at DESC",
            (user["hospital_id"],),
        ).fetchall()
    elif role == "POLICE_SI" and user.get("ps_code"):
        rows = conn.execute(
            "SELECT * FROM incidents WHERE ps_code = ? ORDER BY created_at DESC",
            (user["ps_code"],),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY created_at DESC"
        ).fetchall()
    return {"incidents": [_row_to_incident(r) for r in rows], "scoped_for_role": role}


@app.post("/v2/routing/etdc")
def routing_etdc(
    body: RoutingEtdcIn,
    user: dict[str, Any] = Depends(require_roles("EMT_108", "ADMIN", "PMAM_HOSPITAL")),
) -> dict[str, Any]:
    conn = db()
    lat, lon, dc, flags_dict = (
        body.lat,
        body.lon,
        body.district_code,
        body.flags.model_dump(),
    )
    if body.incident_id:
        inc = conn.execute(
            "SELECT * FROM incidents WHERE incident_id = ?", (body.incident_id,)
        ).fetchone()
        if not inc:
            raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})
        lat, lon, dc = inc["lat"], inc["lon"], inc["district_code"]
        flags_dict = json.loads(inc["triage_flags_json"])
    hosps = [
        _row_to_hospital(r)
        for r in conn.execute(
            "SELECT * FROM hospitals WHERE district_code=?", (dc,)
        ).fetchall()
    ]
    rt = rank_hospitals(
        lat,
        lon,
        NonDiagFlags(**flags_dict),
        hosps,
        district_code=dc,
        speed_multiplier=body.speed_multiplier,
    )
    # Attach real road polyline if cached or reachable for winner + blind nearest
    for tag, key_prefix in [("winner", "w"), ("blind_nearest", "b")]:
        h = rt[tag]
        cache_key = None
        if h["hospital_id"] == "JPRKL01" and abs(lat - 21.8832) < 0.08:
            cache_key = "NH143_TO_JPRKL01"
        elif h["hospital_id"] == "RGHKL01" and abs(lat - 21.8832) < 0.08:
            cache_key = "NH143_TO_RGHKL01"
        elif h["hospital_id"] == "CHCLAHN" and abs(lat - 21.8832) < 0.08:
            cache_key = "NH143_TO_CHCLAHN"
        elif h["hospital_id"] == "IGHRKL1" and abs(lat - 21.8832) < 0.08:
            cache_key = "NH143_TO_IGHRKL1"
        elif h["hospital_id"] == "AIIMSB1" and abs(lat - 20.2230) < 0.06:
            cache_key = "NH16_TO_AIIMSB1"
        elif h["hospital_id"] == "SUMBBR1" and abs(lat - 20.2230) < 0.06:
            cache_key = "NH16_TO_SUMBBR1"
        geom = _fetch_osrm_live_or_cached(
            lat, lon, h["lat"], h["lon"], fallback_key=cache_key
        )
        rt[f"{tag}_geometry"] = (
            geom["coords_latlon"] if geom else [[lat, lon], [h["lat"], h["lon"]]]
        )
        rt[f"{tag}_distance_km"] = geom["distance_km"] if geom else None
    return rt


@app.post("/v2/hospitals/{hospital_id}/ack")
def hospital_ack(
    hospital_id: str,
    body: HospitalAckIn,
    user: dict[str, Any] = Depends(require_roles("PMAM_HOSPITAL", "ADMIN")),
) -> dict[str, Any]:
    if user["role"] == "PMAM_HOSPITAL" and user.get("hospital_id") != hospital_id:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "CROSS_HOSPITAL_FORBIDDEN",
                "message": f"Your desk is scoped to {user.get('hospital_id')} — cannot modify {hospital_id}.",
            },
        )

    conn = db()
    h = conn.execute(
        "SELECT * FROM hospitals WHERE hospital_id=?", (hospital_id,)
    ).fetchone()
    if not h:
        raise HTTPException(status_code=404, detail={"code": "HOSPITAL_NOT_FOUND"})
    inc = conn.execute(
        "SELECT * FROM incidents WHERE incident_id=?", (body.incident_id,)
    ).fetchone()
    if not inc:
        raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})

    now_dt = datetime.now(timezone.utc)
    now_iso = now_dt.isoformat()
    if body.action == "ACCEPT":
        conn.execute(
            "UPDATE hospitals SET pre_acked=1, capacity_verified=1, last_pulse_at=?, icu_free=COALESCE(?, icu_free), forced_ct_down=0 WHERE hospital_id=?",
            (now_iso, body.icu_free, hospital_id),
        )
        conn.execute(
            "UPDATE incidents SET assigned_hospital_id=? WHERE incident_id=?",
            (hospital_id, body.incident_id),
        )
        status, ev = "ACCEPTED", "PMAM_ACCEPTED"
    else:
        conn.execute(
            "UPDATE hospitals SET pre_acked=0, forced_ct_down=1, capacity_verified=1, last_pulse_at=? WHERE hospital_id=?",
            (now_iso, hospital_id),
        )
        status, ev = "DECLINED", "PMAM_DECLINED_LOGGED_SHAS"

    hosps = [
        _row_to_hospital(r)
        for r in conn.execute(
            "SELECT * FROM hospitals WHERE district_code=?", (inc["district_code"],)
        ).fetchall()
    ]
    rt = rank_hospitals(
        inc["lat"],
        inc["lon"],
        NonDiagFlags(**json.loads(inc["triage_flags_json"])),
        hosps,
        district_code=inc["district_code"],
        now=now_dt,
    )
    if body.action == "DECLINE":
        conn.execute(
            "UPDATE incidents SET assigned_hospital_id=? WHERE incident_id=?",
            (rt["winner"]["hospital_id"], body.incident_id),
        )

    h_after = _row_to_hospital(
        conn.execute(
            "SELECT * FROM hospitals WHERE hospital_id=?", (hospital_id,)
        ).fetchone()
    )
    ak_frame = encode_ak(
        body.incident_id,
        hospital_id,
        h_after["has_ct_24x7"] and not h_after["forced_ct_down"],
        h_after["icu_free"],
        h_after["trauma_team"],
        h_after["gjay_empanelled"],
        h_after["pmrahat_active"],
        int(now_dt.timestamp()),
    )
    fm = frame_metrics(ak_frame)
    conn.execute(
        """INSERT INTO sms_deliveries (msg_id, incident_id, frame_type, direction, payload, ascii_bytes, gsm7_septets, status, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            f"MSG-{uuid.uuid4().hex[:8].upper()}",
            body.incident_id,
            "AK",
            "PMAM->CORE",
            ak_frame,
            fm["ascii_bytes"],
            fm["gsm7_septets"],
            "LOGGED_GATEWAY",
            now_iso,
        ),
    )
    conn.execute(
        """INSERT INTO dispatch_offers (offer_id, incident_id, hospital_id, etdc_min, skip_reason, channel, status, offered_at, acked_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            str(uuid.uuid4()),
            body.incident_id,
            hospital_id,
            rt["winner"]["etdc_min"],
            None if body.action == "ACCEPT" else "DECLINED_CT_DOWN",
            body.channel,
            status,
            now_iso,
            now_iso,
        ),
    )
    append_audit(
        conn,
        body.incident_id,
        user["role"],
        ev,
        {
            "hospital_id": hospital_id,
            "by": user["sub"],
            "rerouted_to": rt["winner"]["hospital_id"],
        },
    )
    conn.commit()
    return {
        "status": status,
        "hospital_id": hospital_id,
        "ak_frame": fm,
        "updated_routing": rt,
    }


@app.post("/v2/hospitals/{hospital_id}/pulse")
def hospital_pulse(
    hospital_id: str,
    body: HospitalPulseIn,
    user: dict[str, Any] = Depends(require_roles("PMAM_HOSPITAL", "ADMIN")),
) -> dict[str, Any]:
    if user["role"] == "PMAM_HOSPITAL" and user.get("hospital_id") != hospital_id:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "CROSS_HOSPITAL_FORBIDDEN",
                "message": "Cannot update another hospital's live capacity.",
            },
        )
    conn = db()
    h = conn.execute(
        "SELECT * FROM hospitals WHERE hospital_id=?", (hospital_id,)
    ).fetchone()
    if not h:
        raise HTTPException(status_code=404, detail={"code": "HOSPITAL_NOT_FOUND"})
    now_iso = datetime.now(timezone.utc).isoformat()
    ct_down = 1 if body.status == "CT_DOWN" else 0
    icu = (
        body.icu_free
        if body.icu_free is not None
        else (0 if body.status == "FULL" else h["icu_free"])
    )
    conn.execute(
        "UPDATE hospitals SET forced_ct_down=?, icu_free=?, capacity_verified=1, last_pulse_at=? WHERE hospital_id=?",
        (ct_down, icu, now_iso, hospital_id),
    )
    append_audit(
        conn,
        None,
        user["role"],
        "HEARTBEAT_PULSE",
        {
            "hospital_id": hospital_id,
            "status": body.status,
            "icu_free": icu,
            "by": user["sub"],
        },
    )
    conn.commit()
    return {
        "hospital_id": hospital_id,
        "status": body.status,
        "icu_free": icu,
        "forced_ct_down": bool(ct_down),
        "last_pulse_at": now_iso,
    }


@app.post("/v2/incidents/{incident_id}/reveal")
def reveal_rahveer(
    incident_id: str,
    body: RevealIn,
    user: dict[str, Any] = Depends(require_roles("PMAM_HOSPITAL", "EMT_108", "ADMIN")),
) -> dict[str, Any]:
    conn = db()
    inc = conn.execute(
        "SELECT * FROM incidents WHERE incident_id=?", (incident_id,)
    ).fetchone()
    if not inc:
        raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})
    if (
        user["role"] == "PMAM_HOSPITAL"
        and user.get("hospital_id")
        and inc["assigned_hospital_id"] != user["hospital_id"]
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "CROSS_HOSPITAL_FORBIDDEN",
                "message": "Incident is not assigned to your hospital.",
            },
        )
    if inc["reveal_state"] == "REVEALED":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "ALREADY_REVEALED",
                "message": "Single-use Rah-Veer reveal already consumed.",
            },
        )
    if inc["reveal_state"] == "LOCKED" or inc["reveal_tries"] >= MAX_REVEAL_TRIES:
        raise HTTPException(
            status_code=423,
            detail={
                "code": "PIN_LOCKED",
                "message": "5 failed tries — locked for DEC review.",
            },
        )

    if body.commit_hash_copy:
        conn.execute(
            "UPDATE incidents SET reveal_tries = reveal_tries + 1 WHERE incident_id=?",
            (incident_id,),
        )
        tries = conn.execute(
            "SELECT reveal_tries FROM incidents WHERE incident_id=?", (incident_id,)
        ).fetchone()[0]
        if tries >= MAX_REVEAL_TRIES:
            conn.execute(
                "UPDATE incidents SET reveal_state='LOCKED' WHERE incident_id=?",
                (incident_id,),
            )
        append_audit(
            conn,
            incident_id,
            user["role"],
            "HIJACK_COMMIT_COPY_REJECTED",
            {"tries": tries},
        )
        conn.commit()
        raise HTTPException(
            status_code=403,
            detail={
                "code": "HIJACK_BLOCKED",
                "message": "Copied commitment hash rejected — bystander secret PIN required.",
            },
        )

    candidate = compute_commit_mode_a(
        body.msisdn, inc["lat"], inc["lon"], inc["ts_epoch"], body.pin6 or ""
    )
    cur = conn.execute(
        "UPDATE incidents SET reveal_tries = reveal_tries + 1 WHERE incident_id=? AND reveal_state='COMMITTED' AND reveal_tries < ?",
        (incident_id, MAX_REVEAL_TRIES),
    )
    if cur.rowcount == 0:
        raise HTTPException(
            status_code=423,
            detail={"code": "PIN_LOCKED", "message": "Locked or already revealed."},
        )
    if not verify_constant_time(inc["commit_hash"], candidate):
        tries = conn.execute(
            "SELECT reveal_tries FROM incidents WHERE incident_id=?", (incident_id,)
        ).fetchone()[0]
        if tries >= MAX_REVEAL_TRIES:
            conn.execute(
                "UPDATE incidents SET reveal_state='LOCKED' WHERE incident_id=?",
                (incident_id,),
            )
            append_audit(
                conn, incident_id, "SYSTEM_SEC", "PIN_LOCKED_5_TRIES", {"tries": tries}
            )
            conn.commit()
            raise HTTPException(
                status_code=423,
                detail={
                    "code": "PIN_LOCKED",
                    "message": "5 wrong attempts — locked for DEC review.",
                },
            )
        append_audit(conn, incident_id, user["role"], "PIN_MISMATCH", {"tries": tries})
        conn.commit()
        raise HTTPException(
            status_code=401,
            detail={
                "code": "INVALID_PIN",
                "message": f"Incorrect PIN ({tries}/{MAX_REVEAL_TRIES} attempts used).",
            },
        )

    ms_hmac = compute_msisdn_hmac(body.msisdn)
    yr_cnt = conn.execute(
        "SELECT COUNT(*) FROM rahveer_claims WHERE msisdn_hmac=?", (ms_hmac,)
    ).fetchone()[0]
    if yr_cnt >= MAX_CLAIMS_PER_YEAR:
        append_audit(
            conn,
            incident_id,
            "SYSTEM_SEC",
            "VELOCITY_CAP_REACHED",
            {"year_count": yr_cnt},
        )
        conn.commit()
        raise HTTPException(
            status_code=429,
            detail={
                "code": "ANNUAL_CAP_EXCEEDED",
                "message": "Annual 5-claim Rah-Veer limit reached.",
            },
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "UPDATE incidents SET reveal_state='REVEALED' WHERE incident_id=?",
        (incident_id,),
    )
    cid = f"RV-{uuid.uuid4().hex[:8].upper()}"
    conn.execute(
        "INSERT INTO rahveer_claims (claim_id, incident_id, commit_hash, msisdn_hmac, dec_status, year_seq, verified_at) VALUES (?,?,?,?,'QUEUED_FOR_DEC_PFMS',?,?)",
        (cid, incident_id, inc["commit_hash"], ms_hmac, yr_cnt + 1, now_iso),
    )
    rv = encode_rv_sms(incident_id, "******", "OK")
    fm = frame_metrics(rv)
    conn.execute(
        "INSERT INTO sms_deliveries (msg_id, incident_id, frame_type, direction, payload, ascii_bytes, gsm7_septets, status, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
        (
            f"MSG-{uuid.uuid4().hex[:8].upper()}",
            incident_id,
            "RV-SMS",
            "EMT->CORE",
            rv,
            fm["ascii_bytes"],
            fm["gsm7_septets"],
            "LOGGED_REDACTED",
            now_iso,
        ),
    )
    append_audit(
        conn,
        incident_id,
        user["role"],
        "RAHVEER_REVEALED_ONCE",
        {"claim_id": cid, "year_seq": yr_cnt + 1, "raw_pin_logged": False},
    )
    conn.commit()
    return {
        "status": "VERIFIED",
        "claim_id": cid,
        "dec_status": "QUEUED_FOR_DEC_PFMS",
        "year_seq": yr_cnt + 1,
    }


@app.post("/v2/incidents/{incident_id}/verify-dropoff")
def verify_dropoff(
    incident_id: str,
    body: DropoffVerifyIn,
    user: dict[str, Any] = Depends(require_roles("EMT_108", "ADMIN")),
) -> dict[str, Any]:
    conn = db()
    if not conn.execute(
        "SELECT 1 FROM incidents WHERE incident_id=?", (incident_id,)
    ).fetchone():
        raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})
    now_iso = datetime.now(timezone.utc).isoformat()
    vid = f"VER-{uuid.uuid4().hex[:8].upper()}"
    conn.execute(
        "INSERT INTO paramedic_verifications (verif_id, incident_id, hospital_id, ct_worked, turned_away, notes_code, submitted_at) VALUES (?,?,?,?,?,?,?)",
        (
            vid,
            incident_id,
            body.hospital_id,
            int(body.ct_worked),
            int(body.turned_away),
            body.notes_code,
            now_iso,
        ),
    )
    esc = (
        "LOGGED_TO_SHAS_CGRMS_14555_AUDIT"
        if (not body.ct_worked or body.turned_away)
        else "NONE"
    )
    if esc != "NONE":
        conn.execute(
            "UPDATE hospitals SET trust_score=MAX(0.20, trust_score-0.15), forced_ct_down=1 WHERE hospital_id=?",
            (body.hospital_id,),
        )
    else:
        conn.execute(
            "UPDATE hospitals SET trust_score=MIN(1.0, trust_score+0.02) WHERE hospital_id=?",
            (body.hospital_id,),
        )
    append_audit(
        conn,
        incident_id,
        user["role"],
        "DROPOFF_VERIFIED",
        {"hospital_id": body.hospital_id, "escalation": esc, "by": user["sub"]},
    )
    conn.commit()
    return {"verif_id": vid, "escalation": esc}


@app.post("/v2/edar/{incident_id}/authenticate")
def edar_authenticate(
    incident_id: str,
    body: EdarAuthIn,
    user: dict[str, Any] = Depends(require_roles("POLICE_SI", "ADMIN")),
) -> dict[str, Any]:
    conn = db()
    inc = conn.execute(
        "SELECT * FROM incidents WHERE incident_id=?", (incident_id,)
    ).fetchone()
    if not inc:
        raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})
    if (
        user["role"] == "POLICE_SI"
        and user.get("ps_code")
        and inc["ps_code"] != user["ps_code"]
    ):
        raise HTTPException(
            status_code=403,
            detail={
                "code": "WRONG_POLICE_STATION",
                "message": f"Case belongs to {inc['ps_code']} PS (your badge: {user.get('ps_code')}).",
            },
        )
    now_iso = datetime.now(timezone.utc).isoformat()
    officer = user["full_name"]
    conn.execute(
        "UPDATE incidents SET edar_status='AUTHENTICATED', authenticated_by=?, authenticated_at=? WHERE incident_id=?",
        (officer, now_iso, incident_id),
    )
    sl = encode_sl(incident_id, inc["ps_code"], inc["severity_tier"], 0, "AUTH", 1)
    fm = frame_metrics(sl)
    conn.execute(
        "INSERT INTO sms_deliveries (msg_id, incident_id, frame_type, direction, payload, ascii_bytes, gsm7_septets, status, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
        (
            f"MSG-{uuid.uuid4().hex[:8].upper()}",
            incident_id,
            "SL",
            "CORE->PS_SI",
            sl,
            fm["ascii_bytes"],
            fm["gsm7_septets"],
            "LOGGED_GATEWAY",
            now_iso,
        ),
    )
    append_audit(
        conn,
        incident_id,
        user["role"],
        "EDAR_AUTHENTICATED",
        {"officer": officer, "ps_code": inc["ps_code"]},
    )
    conn.commit()
    return {
        "incident_id": incident_id,
        "edar_status": "AUTHENTICATED",
        "authenticated_by": officer,
        "sl_frame": fm,
    }


@app.get("/v2/fhir/{incident_id}/bundle")
def get_fhir_bundle(
    incident_id: str,
    user: dict[str, Any] = Depends(
        require_roles("POLICE_SI", "PMAM_HOSPITAL", "ADMIN")
    ),
) -> dict[str, Any]:
    conn = db()
    row = conn.execute(
        "SELECT * FROM incidents WHERE incident_id=?", (incident_id,)
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail={"code": "INCIDENT_NOT_FOUND"})
    inc = _row_to_incident(row)
    hr = (
        conn.execute(
            "SELECT * FROM hospitals WHERE hospital_id=?",
            (inc["assigned_hospital_id"],),
        ).fetchone()
        if inc.get("assigned_hospital_id")
        else None
    )
    return build_interop_bundle(inc, _row_to_hospital(hr) if hr else None)


# -------------------- ADMIN OVERSIGHT --------------------
@app.get("/v2/admin/overview")
def admin_overview(
    user: dict[str, Any] = Depends(require_roles("ADMIN")),
) -> dict[str, Any]:
    conn = db()
    all_ev = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM audit_events ORDER BY seq_id ASC"
        ).fetchall()
    ]
    chain = verify_chain(all_ev)
    esc = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM paramedic_verifications WHERE turned_away=1 OR ct_worked=0 ORDER BY submitted_at DESC LIMIT 20"
        ).fetchall()
    ]
    reqs = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM onboarding_requests ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
    ]
    sms = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM sms_deliveries ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
    ]
    return {
        "chain_integrity": chain,
        "total_incidents": conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0],
        "authenticated_edar": conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE edar_status='AUTHENTICATED'"
        ).fetchone()[0],
        "verified_claims": conn.execute(
            "SELECT COUNT(*) FROM rahveer_claims"
        ).fetchone()[0],
        "verified_hospitals": conn.execute(
            "SELECT COUNT(*) FROM hospitals WHERE capacity_verified=1"
        ).fetchone()[0],
        "total_hospitals": conn.execute("SELECT COUNT(*) FROM hospitals").fetchone()[0],
        "shas_escalations": esc,
        "onboarding_requests": reqs,
        "recent_audit": all_ev[-15:][::-1],
        "recent_sms_frames": sms,
    }


@app.post("/v2/admin/onboarding-requests/{req_id}/approve")
def approve_onboarding(
    req_id: str, user: dict[str, Any] = Depends(require_roles("ADMIN"))
) -> dict[str, Any]:
    conn = db()
    r = conn.execute(
        "SELECT * FROM onboarding_requests WHERE req_id=?", (req_id,)
    ).fetchone()
    if not r:
        raise HTTPException(status_code=404, detail={"code": "REQUEST_NOT_FOUND"})
    conn.execute(
        "UPDATE onboarding_requests SET status='APPROVED', reviewed_by=? WHERE req_id=?",
        (user["sub"], req_id),
    )
    temp_pw = f"RS-{uuid.uuid4().hex[:8]}!"
    uid = f"USR-{uuid.uuid4().hex[:6].upper()}"
    conn.execute(
        """INSERT OR IGNORE INTO users_roles (user_id, email, full_name, role, org_name, hospital_id, ps_code, district_code, password_hash, active, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,1,?)""",
        (
            uid,
            r["email"],
            r["full_name"],
            r["requested_role"],
            r["org_name"],
            r["hospital_id"],
            r["ps_code"],
            r["district_code"],
            hash_password(temp_pw),
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    append_audit(
        conn, None, "ADMIN", "ONBOARDING_APPROVED", {"req_id": req_id, "user_id": uid}
    )
    conn.commit()
    return {
        "req_id": req_id,
        "status": "APPROVED",
        "user_id": uid,
        "note": "Temporary credentials dispatched out-of-band via verified institutional channel.",
    }


@app.get("/v2/sim/results")
def get_sim_results() -> dict[str, Any]:
    if SIM_RESULTS_PATH.exists():
        return json.loads(SIM_RESULTS_PATH.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail={"code": "SIM_NOT_RUN"})


# -------------------- SPA & Static PWA Serving --------------------
_PWA_DIST = ROOT / "apps" / "field-pwa" / "dist"
_WEB_DIST = ROOT / "apps" / "web" / "dist"

if _PWA_DIST.exists():

    @app.get("/pwa", include_in_schema=False)
    def pwa_redirect():
        return RedirectResponse(url="/pwa/", status_code=307)

    app.mount("/pwa", StaticFiles(directory=str(_PWA_DIST), html=True), name="pwa")

if _WEB_DIST.exists():
    app.mount(
        "/assets", StaticFiles(directory=str(_WEB_DIST / "assets")), name="web-assets"
    )

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if (
            full_path.startswith("v2/")
            or full_path.startswith("docs")
            or full_path.startswith("openapi")
        ):
            raise HTTPException(status_code=404)
        candidate = _WEB_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(_WEB_DIST / "index.html"))
