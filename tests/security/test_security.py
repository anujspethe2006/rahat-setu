"""Security, Real RBAC & End-to-End Flow Tests (RAHAT-SETU v2.1 Shipping Build)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app import db as db_mod
from services.api.app import main as main_mod
from services.codec.commit_reveal import compute_public_test_vector

client = TestClient(main_mod.app)


def _fresh_db(tmp_path: Path):
    test_db = tmp_path / "ship_test.db"
    conn = db_mod.get_conn(test_db)
    db_mod.init_and_seed(conn)
    main_mod._CONN = conn
    return conn


def _token(email: str, password: str) -> str:
    r = client.post("/v2/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def _hdr(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def test_public_crypto_test_vector_reproducible():
    h = compute_public_test_vector("9876543210", 21.8832, 84.9381, 1797961200, "849217")
    assert h.startswith("396cfedb44971d30c330a335") and len(h) == 64


def test_real_osm_hospitals_and_zero_fake_crashes_on_boot(tmp_path: Path):
    _fresh_db(tmp_path)
    st = client.get("/v2/public/stats").json()
    assert st["network"]["total_hospitals_osm"] >= 100
    assert st["network"]["osrm_routes_cached"] >= 4
    hl = client.get("/v2/health").json()
    assert hl["incidents_active"] == 0  # NO fake garbage crashes injected!


def test_unauthenticated_protected_endpoints_return_401(tmp_path: Path):
    _fresh_db(tmp_path)
    assert client.get("/v2/incidents").status_code == 401
    assert client.get("/v2/admin/overview").status_code == 401
    assert (
        client.post("/v2/edar/OD-SNG-26-00001/authenticate", json={}).status_code == 401
    )
    assert (
        client.post(
            "/v2/hospitals/JPRKL01/ack",
            json={"incident_id": "OD-SNG-26-00001", "action": "ACCEPT"},
        ).status_code
        == 401
    )


def test_full_shipping_flow_and_strict_cross_role_rbac(tmp_path: Path):
    _fresh_db(tmp_path)

    # 1. Public helper reports crash with NO LOGIN (2-3 taps!)
    alert = client.post(
        "/v2/public/helper/alert",
        json={
            "lat": 21.8832,
            "lon": 84.9381,
            "district_code": "SNG",
            "flags": {
                "moi": "M2",
                "helmet": "H0",
                "bleeding": "B1",
                "unresponsive": "U1",
            },
            "caller_phone": "9876543210",
            "ingress_mode": "WEB_HELPER",
            "pin6": "654321",
        },
    )
    assert alert.status_code == 201, alert.text
    inc_id = alert.json()["incident_id"]
    assert alert.json()["digipin_formatted"] == "2M2-KC6-K2TM"
    assert alert.json()["recommended_hospital"]["has_ct_24x7"] is True

    tok_emt = _token("emt@108.odisha.gov.in", "Odisha108#2026!")
    tok_jp = _token("pmam@jphospital.in", "PmamDesk#2026!")
    tok_rgh = _token("pmam@rghrourkela.in", "RghDesk#2026!")
    tok_si_lahn = _token("si.biswal@odishapolice.gov.in", "PoliceEdar#2026!")
    tok_si_khr = _token("si.khordha@odishapolice.gov.in", "KhordhaEdar#2026!")
    tok_admin = _token("admin@rahat-setu.in", "RahatAdmin#2026!")

    # 2. Cross-role blocks (403!)
    assert (
        client.post(
            f"/v2/edar/{inc_id}/authenticate", json={}, headers=_hdr(tok_jp)
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/v2/edar/{inc_id}/authenticate", json={}, headers=_hdr(tok_emt)
        ).status_code
        == 403
    )
    assert (
        client.get("/v2/admin/overview", headers=_hdr(tok_si_lahn)).status_code == 403
    )

    # 3. Cross-hospital & wrong-police-station blocks (403!)
    assert (
        client.post(
            "/v2/hospitals/RGHKL01/pulse",
            json={"status": "CT_DOWN"},
            headers=_hdr(tok_jp),
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/v2/edar/{inc_id}/authenticate", json={}, headers=_hdr(tok_si_khr)
        ).status_code
        == 403
    )

    # 4. Route assigned hospital accepts + hijack blocked + real PIN reveals once + replay 409
    win_hosp = alert.json()["recommended_hospital"]["hospital_id"]
    tok_win = tok_jp if win_hosp == "JPRKL01" else tok_admin
    r_ack = client.post(
        f"/v2/hospitals/{win_hosp}/ack",
        json={"incident_id": inc_id, "action": "ACCEPT"},
        headers=_hdr(tok_win),
    )
    assert r_ack.status_code == 200

    assert (
        client.post(
            f"/v2/incidents/{inc_id}/reveal",
            json={"msisdn": "9999999999", "commit_hash_copy": "deadbeef"},
            headers=_hdr(tok_win),
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/v2/incidents/{inc_id}/reveal",
            json={"msisdn": "9876543210", "pin6": "654321"},
            headers=_hdr(tok_win),
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/v2/incidents/{inc_id}/reveal",
            json={"msisdn": "9876543210", "pin6": "654321"},
            headers=_hdr(tok_win),
        ).status_code
        == 409
    )

    # 5. Police SI authenticates eDAR + FHIR R4 excludes commit_hash
    r_auth = client.post(
        f"/v2/edar/{inc_id}/authenticate",
        json={"notes": "Verified"},
        headers=_hdr(tok_si_lahn),
    )
    assert r_auth.status_code == 200
    fhir = client.get(f"/v2/fhir/{inc_id}/bundle", headers=_hdr(tok_si_lahn)).json()
    assert fhir["fhir_r4_bundle"]["resourceType"] == "Bundle"
    assert alert.json()["commit_prefix24"] not in str(fhir["fhir_r4_bundle"])

    # 6. Admin verifies hash-chain intact & PIN never leaked
    ov = client.get("/v2/admin/overview", headers=_hdr(tok_admin))
    assert ov.status_code == 200
    assert ov.json()["chain_integrity"]["valid"] is True
    assert "654321" not in ov.text

    # 7. Real institutional onboarding request + Admin approval
    onb = client.post(
        "/v2/auth/onboarding-request",
        json={
            "full_name": "Dr. Sen",
            "email": "sen@igh.in",
            "requested_role": "PMAM_HOSPITAL",
            "org_name": "IGH Rourkela",
            "district_code": "SNG",
            "hospital_id": "IGHRKL1",
        },
    )
    assert onb.status_code == 201
    appr = client.post(
        f"/v2/admin/onboarding-requests/{onb.json()['req_id']}/approve",
        headers=_hdr(tok_admin),
    )
    assert appr.status_code == 200
    assert appr.json()["status"] == "APPROVED"

    # Unused RGH token sanity check
    assert (
        client.post(
            "/v2/hospitals/RGHKL01/pulse",
            json={"status": "READY", "icu_free": 3},
            headers=_hdr(tok_rgh),
        ).status_code
        == 200
    )
