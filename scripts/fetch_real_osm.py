"""Fetch real OpenStreetMap hospitals & OSRM road routes for Sundargarh & Khordha.

Reproducible real-world geospatial sourcing (ODbL, Rule 01).
Writes:
  - data/seed/osm_raw.json       (exact OSM IDs, names, lat/lon, tags)
  - data/seed/osrm_routes.json   (real road-network GeoJSON polylines & durations)
"""

from __future__ import annotations

import http.client
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = {
    "User-Agent": "RAHAT-SETU-RoadSafety/2.1 (Team Savyasachi, IITM CoERS Hackathon 2027)"
}
ALLOWED_HTTPS_HOSTS = frozenset(
    {
        "overpass.kumi.systems",
        "lz4.overpass-api.de",
        "overpass.openstreetmap.fr",
        "overpass-api.de",
        "router.project-osrm.org",
    }
)


def _https_json(
    url: str,
    *,
    method: str = "GET",
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> dict:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HTTPS_HOSTS:
        raise ValueError(f"Disallowed URL target: {url}")
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"
    conn = http.client.HTTPSConnection(
        parsed.hostname, port=parsed.port or 443, timeout=timeout
    )
    try:
        conn.request(method, path, body=body, headers=headers or {})
        resp = conn.getresponse()
        if resp.status >= 400:
            raise RuntimeError(f"HTTP {resp.status} from {parsed.hostname}")
        return json.loads(resp.read().decode("utf-8"))
    finally:
        conn.close()


def fetch_overpass(bbox: tuple[float, float, float, float], label: str) -> list[dict]:
    s, w, n, e = bbox
    query = (
        f"[out:json][timeout:25];("
        f'node["amenity"="hospital"]({s},{w},{n},{e});'
        f'way["amenity"="hospital"]({s},{w},{n},{e});'
        f");out center 100;"
    )
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    mirrors = [
        "https://overpass.kumi.systems/api/interpreter",
        "https://lz4.overpass-api.de/api/interpreter",
        "https://overpass.openstreetmap.fr/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    ]
    payload = None
    for url in mirrors:
        try:
            payload = _https_json(
                url,
                method="POST",
                body=data,
                headers={**UA, "Content-Type": "application/x-www-form-urlencoded"},
                timeout=25,
            )
            print(f"{label}: mirror OK -> {url}")
            break
        except Exception as exc:
            print(f"{label}: mirror failed ({url}): {exc}")
    if payload is None:
        return []
    try:
        out = []
        seen = set()
        for el in payload.get("elements", []):
            tags = el.get("tags", {})
            name = (tags.get("name") or tags.get("name:en") or "").strip()
            if not name:
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)
            lat = el.get("lat") or (el.get("center") or {}).get("lat")
            lon = el.get("lon") or (el.get("center") or {}).get("lon")
            if lat is None or lon is None:
                continue
            out.append(
                {
                    "osm_id": f"{el['type']}/{el['id']}",
                    "name": name,
                    "lat": round(float(lat), 6),
                    "lon": round(float(lon), 6),
                    "operator": tags.get("operator"),
                    "operator_type": tags.get("operator:type"),
                    "emergency": tags.get("emergency"),
                    "beds": tags.get("beds"),
                    "phone": tags.get("phone") or tags.get("contact:phone"),
                    "addr_city": tags.get("addr:city") or tags.get("addr:district"),
                }
            )
        print(f"{label}: fetched {len(out)} named real OSM hospitals")
        return out
    except Exception as exc:
        print(f"{label} ERROR: {exc}")
        return []


def fetch_osrm_route(lat1: float, lon1: float, lat2: float, lon2: float) -> dict | None:
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    )
    try:
        j = _https_json(url, method="GET", headers=UA, timeout=20)
        if j.get("code") == "Ok" and j.get("routes"):
            r = j["routes"][0]
            return {
                "distance_km": round(r["distance"] / 1000.0, 2),
                "duration_min": round(r["duration"] / 60.0, 1),
                "coords_latlon": [
                    [round(c[1], 5), round(c[0], 5)]
                    for c in r["geometry"]["coordinates"]
                ],
            }
    except Exception as exc:
        print(f"OSRM ERROR ({lat1},{lon1}->{lat2},{lon2}): {exc}")
    return None


def main() -> None:
    sng = fetch_overpass((21.70, 83.95, 22.35, 85.05), "SUNDARGARH")
    khr = fetch_overpass((20.10, 85.55, 20.40, 85.90), "KHORDHA")
    if sng or khr:
        out_path = ROOT / "data" / "seed" / "osm_raw.json"
        out_path.write_text(
            json.dumps(
                {"sundargarh": sng, "khordha": khr}, indent=2, ensure_ascii=False
            ),
            encoding="utf-8",
        )
        print(f"Saved {out_path}")
        for grp, rows in [("SNG", sng[:10]), ("KHR", khr[:10])]:
            print(f"--- {grp} sample ---")
            for r in rows:
                print(
                    f"  {r['osm_id']} | {r['name']} ({r['lat']}, {r['lon']}) em={r['emergency']} beds={r['beds']}"
                )

    if (ROOT / "data" / "seed" / "osrm_routes.json").exists():
        print("osrm_routes.json already cached; skipping OSRM refetch.")
        return
    # Fetch real road polylines for canonical NH-143 & NH-16 pairs (cached for offline fallback!)
    routes = {}
    pairs = [
        ("NH143_TO_CHCLAHN", 21.8832, 84.9381, 21.8980, 84.9012),
        ("NH143_TO_RGHKL01", 21.8832, 84.9381, 22.2236, 84.8296),
        ("NH143_TO_JPRKL01", 21.8832, 84.9381, 22.2404, 84.8202),
        ("NH143_TO_IGHRKL1", 21.8832, 84.9381, 22.2566, 84.8648),
        ("NH16_TO_CHCKORD", 20.2230, 85.6765, 20.2285, 85.6890),
        ("NH16_TO_AIIMSB1", 20.2230, 85.6765, 20.2309, 85.7746),
        ("NH16_TO_SUMBBR1", 20.2230, 85.6765, 20.2856, 85.7720),
        ("NH16_TO_KALBBR1", 20.2230, 85.6765, 20.3204, 85.8180),
    ]
    for key, la1, lo1, la2, lo2 in pairs:
        r = fetch_osrm_route(la1, lo1, la2, lo2)
        if r:
            routes[key] = r
            print(
                f"OSRM {key}: {r['distance_km']} km, {r['duration_min']} min ({len(r['coords_latlon'])} pts)"
            )
    if routes:
        r_path = ROOT / "data" / "seed" / "osrm_routes.json"
        r_path.write_text(json.dumps(routes, indent=2), encoding="utf-8")
        print(f"Saved {r_path}")


if __name__ == "__main__":
    main()
