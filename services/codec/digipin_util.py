"""India Post DIGIPIN encoder/decoder (Apache 2.0 specification).

Reference: https://github.com/INDIAPOST-gov/digipin (DoP + IIT Hyderabad + ISRO NRSC).
Verified against Dak Bhawan vector: (28.622788, 77.213033) -> '39J-49L-L8T4'.
Grid cell size at level 10: ~3.8 m x 3.8 m across India's 36 deg x 36 deg bounding box.
"""

from __future__ import annotations

MIN_LAT, MAX_LAT = 2.5, 38.5
MIN_LON, MAX_LON = 63.5, 99.5

DIGIPIN_GRID: tuple[tuple[str, ...], ...] = (
    ("F", "C", "9", "8"),
    ("J", "3", "2", "7"),
    ("K", "4", "5", "6"),
    ("L", "M", "P", "T"),
)

_REVERSE: dict[str, tuple[int, int]] = {
    ch: (r, c) for r, row in enumerate(DIGIPIN_GRID) for c, ch in enumerate(row)
}


def encode(lat: float, lon: float, hyphenated: bool = False) -> str:
    """Encode WGS-84 (lat, lon) to a 10-character DIGIPIN (optionally hyphenated 3-3-4)."""
    if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
        raise ValueError(
            f"Coordinate ({lat}, {lon}) outside DIGIPIN bounds "
            f"[{MIN_LAT}, {MAX_LAT}] x [{MIN_LON}, {MAX_LON}]"
        )

    min_lat, max_lat = MIN_LAT, MAX_LAT
    min_lon, max_lon = MIN_LON, MAX_LON
    chars: list[str] = []

    for _ in range(10):
        lat_div = (max_lat - min_lat) / 4.0
        lon_div = (max_lon - min_lon) / 4.0

        # Row index 0 is northernmost (descending latitude)
        row = 3 - int((lat - min_lat) / lat_div)
        if row < 0:
            row = 0
        elif row > 3:
            row = 3

        col = int((lon - min_lon) / lon_div)
        if col < 0:
            col = 0
        elif col > 3:
            col = 3

        chars.append(DIGIPIN_GRID[row][col])

        max_lat = max_lat - lat_div * row
        min_lat = max_lat - lat_div
        min_lon = min_lon + lon_div * col
        max_lon = min_lon + lon_div

    raw = "".join(chars)
    return format_hyphenated(raw) if hyphenated else raw


def decode(code: str) -> tuple[float, float]:
    """Decode a 10-char (or 3-3-4 hyphenated) DIGIPIN to cell-center (lat, lon)."""
    raw = normalize(code)
    min_lat, max_lat = MIN_LAT, MAX_LAT
    min_lon, max_lon = MIN_LON, MAX_LON

    for ch in raw:
        if ch not in _REVERSE:
            raise ValueError(f"Invalid DIGIPIN symbol: {ch!r}")
        row, col = _REVERSE[ch]
        lat_div = (max_lat - min_lat) / 4.0
        lon_div = (max_lon - min_lon) / 4.0

        max_lat = max_lat - lat_div * row
        min_lat = max_lat - lat_div
        min_lon = min_lon + lon_div * col
        max_lon = min_lon + lon_div

    return round((min_lat + max_lat) / 2.0, 6), round((min_lon + max_lon) / 2.0, 6)


def normalize(code: str) -> str:
    """Strip hyphens/whitespace and validate canonical 10-char DIGIPIN."""
    raw = code.replace("-", "").replace(" ", "").upper()
    if len(raw) != 10 or any(ch not in _REVERSE for ch in raw):
        raise ValueError(f"Invalid DIGIPIN: {code!r}")
    return raw


def format_hyphenated(code: str) -> str:
    """Format canonical 10-char code as XXX-XXX-XXXX for UI, eDAR, and voice readback."""
    raw = normalize(code)
    return f"{raw[:3]}-{raw[3:6]}-{raw[6:]}"
