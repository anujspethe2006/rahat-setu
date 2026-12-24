"""Production CLI to provision or rotate institutional RBAC accounts safely.

Usage:
  python scripts/bootstrap_accounts.py --list
  python scripts/bootstrap_accounts.py --email doc@hosp.in --name "Dr. Das" --role PMAM_HOSPITAL --org "JP Hosp" --hospital JPRKL01 --district SNG --password "StrongPassword#1"
"""

from __future__ import annotations

import argparse
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from services.api.app.auth import hash_password
    from services.api.app.db import get_conn, init_and_seed

    p = argparse.ArgumentParser()
    p.add_argument("--list", action="store_true")
    p.add_argument("--email")
    p.add_argument("--name")
    p.add_argument("--role", choices=["EMT_108", "PMAM_HOSPITAL", "POLICE_SI", "ADMIN"])
    p.add_argument("--org", default="Odisha Road Safety Network")
    p.add_argument("--hospital", default=None)
    p.add_argument("--ps", default=None)
    p.add_argument("--district", default="SNG", choices=["SNG", "KHR", "ALL"])
    p.add_argument("--password")
    args = p.parse_args()

    conn = get_conn()
    init_and_seed(conn)

    if args.list:
        rows = conn.execute(
            "SELECT user_id, email, role, org_name, hospital_id, ps_code, district_code FROM users_roles"
        ).fetchall()
        for r in rows:
            print(
                f"{r['role']:14s} | {r['email']:32s} | hosp={r['hospital_id'] or '-':8s} | ps={r['ps_code'] or '-':5s} | {r['org_name']}"
            )
        return

    if not (args.email and args.name and args.role and args.password):
        p.error(
            "--email, --name, --role, and --password are required when creating/rotating an account."
        )

    pw_hash = hash_password(args.password)
    existing = conn.execute(
        "SELECT user_id FROM users_roles WHERE lower(email)=?", (args.email.lower(),)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE users_roles SET password_hash=?, role=?, full_name=?, hospital_id=?, ps_code=? WHERE user_id=?",
            (
                pw_hash,
                args.role,
                args.name,
                args.hospital,
                args.ps,
                existing["user_id"],
            ),
        )
        print(f"Rotated password for {args.email} ({args.role})")
    else:
        uid = f"USR-{uuid.uuid4().hex[:6].upper()}"
        conn.execute(
            """INSERT INTO users_roles (user_id, email, full_name, role, org_name, hospital_id, ps_code, district_code, password_hash, active, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,1,?)""",
            (
                uid,
                args.email.lower(),
                args.name,
                args.role,
                args.org,
                args.hospital,
                args.ps,
                args.district,
                pw_hash,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        print(f"Created account {uid}: {args.email} ({args.role})")
    conn.commit()


if __name__ == "__main__":
    main()
