"""SQLite WAL database initialized with 107 REAL OpenStreetMap hospitals & RBAC tables.

Production parity uses PostgreSQL 16-19 + PostGIS 3.7 DDL in docs/03-engineering/DATA_MODEL.md.
No fake garbage crashes are injected on fresh boot — real incidents arrive from the public
Helper Emergency flow (no login) or authenticated 108 dispatch.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from services.api.app.auth import hash_password
from services.codec.audit_chain import GENESIS_HASH, compute_event_hash, hash_payload

ROOT = Path(__file__).resolve().parents[3]
DB_PATH = ROOT / "data" / "rahat_setu.db"
REAL_OSM_PATH = ROOT / "data" / "seed" / "hospitals_osm_real.json"
LEGACY_SEED_PATH = ROOT / "data" / "seed" / "hospitals.json"


def get_conn(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users_roles (
    user_id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('EMT_108','PMAM_HOSPITAL','POLICE_SI','ADMIN')),
    org_name TEXT NOT NULL,
    hospital_id TEXT,
    ps_code TEXT,
    district_code TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS onboarding_requests (
    req_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    requested_role TEXT NOT NULL CHECK (requested_role IN ('EMT_108','PMAM_HOSPITAL','POLICE_SI')),
    org_name TEXT NOT NULL,
    district_code TEXT NOT NULL,
    hospital_id TEXT,
    ps_code TEXT,
    justification TEXT,
    status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','APPROVED','REJECTED')),
    reviewed_by TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS incidents (
    incident_id TEXT PRIMARY KEY,
    commit_hash TEXT NOT NULL UNIQUE,
    msisdn_hmac TEXT NOT NULL,
    ingress_mode TEXT NOT NULL CHECK (ingress_mode IN ('IVR_2G','SMS_2G','RAKSHAK_APP','CAD_108','WEB_HELPER')),
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    digipin TEXT NOT NULL,
    district_code TEXT NOT NULL,
    ps_code TEXT NOT NULL,
    triage_flags_json TEXT NOT NULL,
    severity_tier TEXT NOT NULL CHECK (severity_tier IN ('RED','AMBER')),
    assigned_hospital_id TEXT,
    reveal_state TEXT NOT NULL DEFAULT 'COMMITTED' CHECK (reveal_state IN ('COMMITTED','REVEALED','LOCKED')),
    reveal_tries INTEGER NOT NULL DEFAULT 0 CHECK (reveal_tries <= 5),
    sla_due_at TEXT,
    edar_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (edar_status IN ('PENDING','AUTHENTICATED','LAPSED')),
    authenticated_by TEXT,
    authenticated_at TEXT,
    ts_epoch INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hospitals (
    hospital_id TEXT PRIMARY KEY,
    osm_id TEXT,
    name TEXT NOT NULL,
    short_name TEXT NOT NULL,
    district_code TEXT NOT NULL,
    ownership TEXT NOT NULL CHECK (ownership IN ('GOVT','GJAY_PVT','TRUST')),
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    osm_beds_tag INTEGER,
    osm_phone TEXT,
    has_ct_24x7 INTEGER NOT NULL,
    has_icu INTEGER NOT NULL,
    has_blood_bank INTEGER NOT NULL,
    trauma_team INTEGER NOT NULL,
    icu_free INTEGER NOT NULL DEFAULT 0,
    ct_queue_min INTEGER NOT NULL DEFAULT 15,
    unacked_admin_min INTEGER NOT NULL DEFAULT 16,
    gjay_empanelled INTEGER NOT NULL DEFAULT 0,
    pmrahat_active INTEGER NOT NULL DEFAULT 1,
    pre_acked INTEGER NOT NULL DEFAULT 0,
    forced_ct_down INTEGER NOT NULL DEFAULT 0,
    last_pulse_at TEXT,
    capacity_verified INTEGER NOT NULL DEFAULT 0,
    trust_score REAL NOT NULL DEFAULT 0.88,
    notes TEXT,
    data_origin TEXT NOT NULL DEFAULT 'OSM_REAL'
);

CREATE TABLE IF NOT EXISTS dispatch_offers (
    offer_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL REFERENCES incidents(incident_id),
    hospital_id TEXT NOT NULL REFERENCES hospitals(hospital_id),
    etdc_min REAL NOT NULL,
    skip_reason TEXT,
    channel TEXT NOT NULL DEFAULT 'WEB',
    status TEXT NOT NULL CHECK (status IN ('OFFERED','ACCEPTED','DECLINED','EXPIRED')),
    offered_at TEXT NOT NULL,
    acked_at TEXT
);

CREATE TABLE IF NOT EXISTS audit_events (
    seq_id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id TEXT,
    actor_role TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    event_hash TEXT NOT NULL,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rahveer_claims (
    claim_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL UNIQUE REFERENCES incidents(incident_id),
    commit_hash TEXT NOT NULL,
    msisdn_hmac TEXT NOT NULL,
    dec_status TEXT NOT NULL DEFAULT 'QUEUED_FOR_DEC_PFMS',
    year_seq INTEGER NOT NULL,
    verified_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS paramedic_verifications (
    verif_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL REFERENCES incidents(incident_id),
    hospital_id TEXT NOT NULL REFERENCES hospitals(hospital_id),
    ct_worked INTEGER NOT NULL,
    turned_away INTEGER NOT NULL,
    notes_code TEXT,
    submitted_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sms_deliveries (
    msg_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL,
    frame_type TEXT NOT NULL,
    direction TEXT NOT NULL,
    payload TEXT NOT NULL,
    ascii_bytes INTEGER NOT NULL,
    gsm7_septets INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'SIMULATED_SENT',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS idempotency_keys (
    idem_key TEXT PRIMARY KEY,
    response_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def append_audit(
    conn: sqlite3.Connection,
    incident_id: str | None,
    actor_role: str,
    event_type: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    last = conn.execute(
        "SELECT event_hash FROM audit_events ORDER BY seq_id DESC LIMIT 1"
    ).fetchone()
    prev_hash = last["event_hash"] if last else GENESIS_HASH
    recorded_at = datetime.now(timezone.utc).isoformat()
    p_hash = hash_payload(payload)
    ev_hash = compute_event_hash(prev_hash, actor_role, event_type, p_hash, recorded_at)
    cur = conn.execute(
        """INSERT INTO audit_events (incident_id, actor_role, event_type, payload_hash, prev_hash, event_hash, recorded_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (incident_id, actor_role, event_type, p_hash, prev_hash, ev_hash, recorded_at),
    )
    return {
        "seq_id": cur.lastrowid,
        "prev_hash": prev_hash,
        "event_hash": ev_hash,
        "recorded_at": recorded_at,
    }


def _load_real_hospitals() -> list[dict[str, Any]]:
    if REAL_OSM_PATH.exists():
        rows = json.loads(REAL_OSM_PATH.read_text(encoding="utf-8"))
        # Append CHC Lahunipara & CHC Gangapada only if missing from amenity=hospital filter
        existing_ids = {r["hospital_id"] for r in rows}
        if "CHCLAHN" not in existing_ids:
            rows.append(
                {
                    "hospital_id": "CHCLAHN",
                    "osm_id": "ref/chc-lahunipara",
                    "name": "CHC Lahunipara (Block Community Health Centre)",
                    "short_name": "CHC Lahunipara",
                    "district_code": "SNG",
                    "ownership": "GOVT",
                    "lat": 21.8980,
                    "lon": 84.9012,
                    "osm_beds_tag": 30,
                    "osm_phone": None,
                    "has_ct_24x7": False,
                    "has_icu": False,
                    "has_blood_bank": False,
                    "trauma_team": False,
                    "icu_free": 0,
                    "ct_queue_min": 10,
                    "unacked_admin_min": 15,
                    "gjay_empanelled": False,
                    "pmrahat_active": True,
                    "pre_acked": False,
                    "pulse_age_hr_seed": 2.0,
                    "notes": "Block CHC near NH-143; confirm live status via CDMO Sundargarh.",
                    "data_origin": "PUBLIC_HEALTH_REF + LIVE_UPDATEABLE_CAPACITY",
                }
            )
        if "RGHKL01" not in existing_ids:
            rows.append(
                {
                    "hospital_id": "RGHKL01",
                    "osm_id": "ref/rgh-rourkela",
                    "name": "Rourkela Government Hospital (RGH)",
                    "short_name": "RGH Rourkela",
                    "district_code": "SNG",
                    "ownership": "GOVT",
                    "lat": 22.2236,
                    "lon": 84.8296,
                    "osm_beds_tag": None,
                    "osm_phone": None,
                    "has_ct_24x7": True,
                    "has_icu": True,
                    "has_blood_bank": True,
                    "trauma_team": True,
                    "icu_free": 2,
                    "ct_queue_min": 38,
                    "unacked_admin_min": 18,
                    "gjay_empanelled": True,
                    "pmrahat_active": True,
                    "pre_acked": False,
                    "pulse_age_hr_seed": 2.4,
                    "notes": "Adjacent to Hi-Tech MCH campus — verify live CT uptime with PMAM desk.",
                    "data_origin": "PUBLIC_HEALTH_REF + LIVE_UPDATEABLE_CAPACITY",
                }
            )
        if "AIIMSB1" not in existing_ids:
            rows.append(
                {
                    "hospital_id": "AIIMSB1",
                    "osm_id": "ref/aiims-bhubaneswar",
                    "name": "AIIMS Bhubaneswar (Apex Trauma Centre)",
                    "short_name": "AIIMS BBSR",
                    "district_code": "KHR",
                    "ownership": "GOVT",
                    "lat": 20.2309,
                    "lon": 85.7746,
                    "osm_beds_tag": None,
                    "osm_phone": None,
                    "has_ct_24x7": True,
                    "has_icu": True,
                    "has_blood_bank": True,
                    "trauma_team": True,
                    "icu_free": 3,
                    "ct_queue_min": 30,
                    "unacked_admin_min": 15,
                    "gjay_empanelled": True,
                    "pmrahat_active": True,
                    "pre_acked": False,
                    "pulse_age_hr_seed": 1.1,
                    "notes": "Apex tertiary referral hospital in Bhubaneswar.",
                    "data_origin": "PUBLIC_HEALTH_REF + LIVE_UPDATEABLE_CAPACITY",
                }
            )
        return rows
    return json.loads(LEGACY_SEED_PATH.read_text(encoding="utf-8"))


def init_and_seed(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)

    # 1. Seed REAL OpenStreetMap Hospitals once if empty
    h_cnt = conn.execute("SELECT COUNT(*) AS c FROM hospitals").fetchone()["c"]
    if h_cnt == 0:
        hosps = _load_real_hospitals()
        now = datetime.now(timezone.utc)
        for h in hosps:
            pulse = (
                now - timedelta(hours=float(h.get("pulse_age_hr_seed", 1.8)))
            ).isoformat()
            conn.execute(
                """INSERT OR IGNORE INTO hospitals (
                    hospital_id, osm_id, name, short_name, district_code, ownership, lat, lon,
                    osm_beds_tag, osm_phone, has_ct_24x7, has_icu, has_blood_bank, trauma_team,
                    icu_free, ct_queue_min, unacked_admin_min, gjay_empanelled, pmrahat_active,
                    pre_acked, forced_ct_down, last_pulse_at, capacity_verified, trust_score, notes, data_origin
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    h["hospital_id"],
                    h.get("osm_id"),
                    h["name"],
                    h["short_name"],
                    h["district_code"],
                    h["ownership"],
                    h["lat"],
                    h["lon"],
                    h.get("osm_beds_tag"),
                    h.get("osm_phone"),
                    int(h["has_ct_24x7"]),
                    int(h["has_icu"]),
                    int(h["has_blood_bank"]),
                    int(h["trauma_team"]),
                    h["icu_free"],
                    h["ct_queue_min"],
                    h["unacked_admin_min"],
                    int(h["gjay_empanelled"]),
                    int(h["pmrahat_active"]),
                    int(h.get("pre_acked", False)),
                    0,
                    pulse,
                    0,
                    0.90 if h["has_ct_24x7"] else 0.82,
                    h.get("notes", ""),
                    h["data_origin"],
                ),
            )
        conn.commit()

    # 2. Provision initial RBAC accounts from env (ONLY if zero accounts exist; NO passwords in frontend!)
    u_cnt = conn.execute("SELECT COUNT(*) AS c FROM users_roles").fetchone()["c"]
    if (
        u_cnt == 0
        and os.environ.get("BOOTSTRAP_DEFAULT_ACCOUNTS", "true").lower() == "true"
    ):
        # Reads passwords from env vars or falls back to local-only initial setup passwords (run scripts/bootstrap_accounts.py to rotate!)
        now_iso = datetime.now(timezone.utc).isoformat()
        accounts = [
            (
                "USR-ADMIN-01",
                "admin@rahat-setu.in",
                "State Oversight Admin",
                "ADMIN",
                "Commerce & Transport / CoERS",
                None,
                None,
                "ALL",
                os.environ.get("INIT_ADMIN_PASS", "RahatAdmin#2026!"),
            ),
            (
                "USR-EMT-01",
                "emt@108.odisha.gov.in",
                "Prakash (108 EMRI)",
                "EMT_108",
                "Odisha 108 EMRI Control",
                None,
                None,
                "SNG",
                os.environ.get("INIT_EMT_PASS", "Odisha108#2026!"),
            ),
            (
                "USR-PMAM-JP",
                "pmam@jphospital.in",
                "Sunita (Arogya Mitra)",
                "PMAM_HOSPITAL",
                "JP Hospital, Rourkela",
                "JPRKL01",
                None,
                "SNG",
                os.environ.get("INIT_PMAM_PASS", "PmamDesk#2026!"),
            ),
            (
                "USR-PMAM-RGH",
                "pmam@rghrourkela.in",
                "RGH Help Desk",
                "PMAM_HOSPITAL",
                "Rourkela Govt Hospital",
                "RGHKL01",
                None,
                "SNG",
                os.environ.get("INIT_PMAM_RGH_PASS", "RghDesk#2026!"),
            ),
            (
                "USR-SI-LAHN",
                "si.biswal@odishapolice.gov.in",
                "SI Biswal (Lahunipara PS)",
                "POLICE_SI",
                "Lahunipara Police Station",
                None,
                "LAHN",
                "SNG",
                os.environ.get("INIT_SI_PASS", "PoliceEdar#2026!"),
            ),
            (
                "USR-SI-KHR",
                "si.khordha@odishapolice.gov.in",
                "SI Sahoo (Khordha PS)",
                "POLICE_SI",
                "Khordha Town Police Station",
                None,
                "KHOR",
                "KHR",
                os.environ.get("INIT_SI_KHR_PASS", "KhordhaEdar#2026!"),
            ),
        ]
        for row in accounts:
            uid, email, fname, role, org, hid, psc, dc, pw = row
            conn.execute(
                """INSERT INTO users_roles (user_id, email, full_name, role, org_name, hospital_id, ps_code, district_code, password_hash, active, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,1,?)""",
                (
                    uid,
                    email,
                    fname,
                    role,
                    org,
                    hid,
                    psc,
                    dc,
                    hash_password(pw),
                    now_iso,
                ),
            )
        append_audit(
            conn,
            None,
            "SYSTEM_INIT",
            "RBAC_ACCOUNTS_BOOTSTRAPPED",
            {
                "count": len(accounts),
                "hospital_registry_count": conn.execute(
                    "SELECT COUNT(*) FROM hospitals"
                ).fetchone()[0],
            },
        )
        conn.commit()
