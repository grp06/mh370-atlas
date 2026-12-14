"""Rebuild independent detector windows from Light Every Night RP2, in scan order."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import rasterio
import requests
from rasterio.windows import Window

ROOT = "https://globalnightlight.s3.amazonaws.com/"
# YYYYMMDD, detector row and column, location to search, rounded peak if known.
targets = [
    ("20140307", 858, 1311, 94.1292, 5.3687, 0.9336),
    ("20140307", 948, 1359, 94.3188, 4.7354, 0.9021),
    ("20140406", 1117, 2713, 94.2271, 5.3167, 0.9497),
    ("20160311", 1995, 1974, 94.1896, 5.9729, 0.7499),
    ("20161101", 838, 1786, 94.1750, 5.3375, 0.7916),
    ("20131103", 2790, 2233, 94.1625, 5.4208, 0.6662),
]


def keys(day, kind, suffix):
    params = {"list-type": "2", "prefix": f"npp_{day[:6]}/{kind}_npp_d{day}_t1"}
    resp = requests.get(ROOT, params=params, timeout=40)
    resp.raise_for_status()
    data = ET.fromstring(resp.content)
    assert data.findtext("{*}IsTruncated") == "false"
    return [k.text for k in data.findall(".//{*}Key") if k.text.endswith(suffix)]


def window(day, row, col, x, y, peak):
    urls = keys(day, "SVDNB", ".rade9.co.tif")
    geo = keys(day, "GDNBO", ".co.tif")
    order = ("1854027",) if day == "20140307" else ("18", "19", "17")
    for url in urls:
        if not url.split("_t")[1].startswith(order):
            continue
        orbit = url.split("_c")[0].split("SVDNB_")[1]
        with rasterio.open(ROOT + url) as src:
            i, j = src.index(x, y)
            if not (0 <= i < src.height and 0 <= j < src.width):
                continue
            win = Window(j - 85, i - 85, 171, 171)
            rad = src.read(1, window=win, boundless=True, fill_value=-999)
            transform = src.window_transform(win)
        if peak and not np.isclose(rad, peak, atol=0.00006).any():
            continue
        links = [url]
        arrays = []
        for band in ("lines", "samples"):
            (key,) = [
                k for k in geo if orbit in k and k.endswith("." + band + ".co.tif")
            ]
            links.append(key)
            with rasterio.open(ROOT + key) as src:
                assert transform.almost_equals(src.window_transform(win))
                arrays.append(src.read(1, window=win, boundless=True).astype(int))
        a, b = arrays
        center = (a == row) & (b == col)
        if not center.any():
            continue
        value = float(rad[center][0])
        if peak:
            assert abs(value - peak) < 0.00006
        radius = 15
        take = (
            (abs(a - row) <= radius)
            & (abs(b - col) <= radius)
            & np.isfinite(rad)
            & (rad > -1.5)
        )
        data = np.full((31, 31), np.nan)
        data[a[take] - row + radius, b[take] - col + radius] = rad[take]
        assert np.array_equal(
            data[a[take] - row + radius, b[take] - col + radius], rad[take]
        )
        r, c = np.where(center)
        lon, lat = transform * (c.mean() + 0.5, r.mean() + 0.5)
        return dict(
            day=day,
            line=row,
            sample=col,
            lon=round(float(lon), 6),
            lat=round(float(lat), 6),
            peak=round(value, 6),
            sources=[ROOT + k for k in links],
            values=[round(float(v), 5) if np.isfinite(v) else None for v in data.flat],
        )
    raise ValueError(f"No source match for {day}, {row}/{col}")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        GDAL_HTTP_TIMEOUT=35,
        GDAL_HTTP_MAX_RETRY="2",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
    ):
        for i in range(len(targets)):
            if len(sys.argv) > 2 and str(i) not in sys.argv[2:]:
                continue
            dest = out / f"light-{i}.json"
            data = window(*targets[i])
            print(
                i,
                data["lon"],
                data["lat"],
                data["peak"],
                data["values"].count(None),
                flush=True,
            )
            dest.write_text(json.dumps(data, separators=(",", ":")) + "\n")
