"""Unit tests for DIGIPIN, GSM-7 SMS codecs, and ETDC routing (RAHAT-SETU v2.1)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from services.codec.digipin_util import decode, encode, format_hyphenated
from services.codec.sms_codec import (
    NonDiagFlags,
    ascii_bytes,
    build_sms_uri,
    encode_2g_txt,
    encode_ak,
    encode_cr,
    encode_rv_sms,
    encode_sl,
    gsm7_septets,
    parse_2g_txt,
)
from services.routing.etdc_router import rank_hospitals
from services.sim import sim_benchmark

ROOT = Path(__file__).resolve().parents[2]


def test_digipin_dak_bhawan_and_odisha_vectors():
    assert encode(28.622788, 77.213033, hyphenated=True) == "39J-49L-L8T4"
    dp_lahn = encode(21.8832, 84.9381, hyphenated=True)
    assert dp_lahn == "2M2-KC6-K2TM"
    lat, lon = decode(dp_lahn)
    assert abs(lat - 21.8832) < 0.001 and abs(lon - 84.9381) < 0.001
    assert format_hyphenated("2M2KC6K2TM") == "2M2-KC6-K2TM"


def test_gsm7_frames_exact_bytes_and_septets():
    flags = NonDiagFlags(moi="M2", helmet="H0", bleeding="B1", unresponsive="U1")
    cr = encode_cr(
        "396cfedb44971d30c330a335", 21.8832, 84.9381, "2M2KC6K2TM", flags, 1797961200
    )
    txt = encode_2g_txt(21.8832, 84.9381, flags, "849217")
    rv = encode_rv_sms("OD-SNG-26-08841", "849217", "OK")
    ak = encode_ak("OD-SNG-26-08841", "JPRKL01", True, 4, True, True, True, 1797961290)
    sl = encode_sl("OD-SNG-26-08841", "LAHN", "RED", 6, "PEND", 1)

    assert (ascii_bytes(cr), gsm7_septets(cr)) == (80, 89)
    assert (ascii_bytes(txt), gsm7_septets(txt)) == (38, 38)
    assert (ascii_bytes(rv), gsm7_septets(rv)) == (32, 36)
    assert (ascii_bytes(ak), gsm7_septets(ak)) == (65, 74)
    assert (ascii_bytes(sl), gsm7_septets(sl)) == (62, 69)

    parsed = parse_2g_txt(txt)
    assert parsed["pin6"] == "849217" and parsed["flags"].moi == "M2"
    uri = build_sms_uri("112", txt)
    assert uri.startswith("sms:112?body=RS2%20")


def test_etdc_nh143_skips_chc_lahunipara_and_sensitivity():
    hosps = json.loads(
        (ROOT / "data" / "seed" / "hospitals.json").read_text(encoding="utf-8")
    )
    corridors = json.loads(
        (ROOT / "data" / "seed" / "corridors.json").read_text(encoding="utf-8")
    )
    now = datetime.now(timezone.utc)
    for h in hosps:
        h["last_pulse_at"] = (now - timedelta(hours=h["pulse_age_hr_seed"])).isoformat()
    cmap = corridors["NH143_LAHUNIPARA"]["corridor_drive_min"]
    flags = NonDiagFlags(moi="M2", helmet="H0", bleeding="B1", unresponsive="U1")

    res = rank_hospitals(
        21.8832,
        84.9381,
        flags,
        hosps,
        district_code="SNG",
        corridor_drive_map=cmap,
        now=now,
    )
    by_id = {r["hospital_id"]: r for r in res["ranked"]}

    assert res["blind_nearest"]["hospital_id"] == "CHCLAHN"
    assert by_id["CHCLAHN"]["etdc_min"] == 146.0
    assert by_id["RGHKL01"]["etdc_min"] == 126.0
    assert by_id["JPRKL01"]["etdc_min"] == 81.0
    assert res["winner"]["hospital_id"] == "JPRKL01"
    assert res["minutes_saved_vs_blind"] == 65.0
    assert "SKIP CHC Lahunipara" in res["emt_directive"]

    # Sensitivity: RGH queue 18m -> JP wins by -25m (81 vs 106)
    for h in hosps:
        if h["hospital_id"] == "RGHKL01":
            h["ct_queue_min"] = 18
    res2 = rank_hospitals(
        21.8832,
        84.9381,
        flags,
        hosps,
        district_code="SNG",
        corridor_drive_map=cmap,
        now=now,
    )
    rgh2 = next(r for r in res2["ranked"] if r["hospital_id"] == "RGHKL01")
    assert rgh2["etdc_min"] == 106.0
    assert rgh2["etdc_min"] - 81.0 == 25.0


def test_sim_benchmark_smoke_and_reproducibility(tmp_path: Path, monkeypatch):
    seed_dir = tmp_path / "data" / "seed"
    seed_dir.mkdir(parents=True)
    (seed_dir / "hospitals.json").write_text(
        (ROOT / "data" / "seed" / "hospitals.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    monkeypatch.setattr(sim_benchmark, "ROOT", tmp_path)

    res1 = sim_benchmark.simulate_grid(n_crashes=20, seed=42)
    res2 = sim_benchmark.simulate_grid(n_crashes=20, seed=42)

    assert res1["schema_version"] == "sim-v1.0"
    assert res1["data_origin"] == "SIMULATED_MONTE_CARLO"
    assert len(res1["sweeps"]) == 9
    assert res1["headline_20pct_stale_dry"] == res2["headline_20pct_stale_dry"]

    out_json = tmp_path / "data" / "sim_results.json"
    assert out_json.is_file()
    assert json.loads(out_json.read_text(encoding="utf-8"))["seed"] == 42
