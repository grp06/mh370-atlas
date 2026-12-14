"""Make compact track extracts and repeat the 2014 comparison. See README for input names."""

import json
import sys
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile

import duckdb
import numpy as np
import pandas as pd
from pyproj import Geod, Transformer
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.spatial import cKDTree

src = Path(sys.argv[1])
out = Path(sys.argv[2])
earth = Geod(ellps="WGS84")
xyz = Transformer.from_crs(4979, 4978, always_xy=True)


def write(name, data):
    (out / name).write_text(
        json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n"
    )


def isabu():
    with (src / "isa.zip").open("rb") as f:
        assert (
            file_digest(f, "sha256").hexdigest()
            == "f53a2cec511c5fdab37ef009d9c58b496c082c1ec48aa7f69875e5d1114d0679"
        )
    with ZipFile(src / "isa.zip") as f:
        frames = [
            pd.read_csv(f.open(f"Figure 1/geo{i}(qc).txt"), sep="\t") for i in [1, 2]
        ]
    q = pd.concat(frames, ignore_index=True)
    q = q[q.Lon.between(73, 74.5) & q.Lat.between(-9, -3)]
    dates = pd.to_datetime(q.Time, utc=True)
    assert len(q) == 27697 and (dates.diff().iloc[1:] == pd.Timedelta(seconds=1)).all()
    lon, lat = q.Lon.values, q.Lat.values
    grid = np.load(src / "grid.npz")
    depth = grid["depth_m"][
        np.clip(((lat + 9) * 240).astype(int), 0, 1439),
        np.clip(((lon - 73) * 240).astype(int), 0, 359),
    ]
    km = earth.inv(lon[:-1], lat[:-1], lon[1:], lat[1:])[2] / 1000
    deep = depth >= 5000
    # Retain the endpoints of every crossing of the threshold in the one-minute extract.
    changes = np.where(np.diff(deep.astype(int)))[0]
    keep = np.unique(np.r_[np.arange(0, len(q), 60), changes, changes + 1, len(q) - 1])
    rows = [
        [int(i), round(lon[i], 6), round(lat[i], 6), int(depth[i]), round(d, 4)]
        for i, d in zip(keep, np.r_[0, km.cumsum()][keep])
    ]
    doc = dict(
        first=dates.iloc[0].isoformat(),
        last=dates.iloc[-1].isoformat(),
        samples=len(q),
        km=round(km.sum(), 3),
        deepKm=round(km[deep[:-1] & deep[1:]].sum(), 3),
        deepSeconds=int(deep.sum()),
        maxDepth=int(depth.max()),
    )
    print(doc)
    write("isabu.json", dict(**doc, points=rows))


def arc(height):
    # As in the original atlas ranges.py, cubic Hermite interpolation at 00:19:29.416.
    x = (1169.416 - 600) / 600
    s = np.array(
        [
            [18177.5, 38051.7, 440.0],
            [0.00160, -0.00151, -0.08188],
            [18178.4, 38050.8, 390.5],
            [0.00150, -0.00158, -0.08321],
        ]
    )
    sat = (
        np.array(
            [
                2 * x**3 - 3 * x * x + 1,
                600 * (x**3 - 2 * x * x + x),
                -2 * x**3 + 3 * x * x,
                600 * (x**3 - x * x),
            ]
        )
        @ s
    )
    slant = 0.299792458 * (18400 + 495679) / 2 - np.linalg.norm(
        sat - [-2368.8, 4881.1, -3342.0]
    )

    def crossing(y):
        def residual(lon):
            return (
                np.linalg.norm(np.array(xyz.transform(lon, y, height)) / 1000 - sat)
                - slant
            )

        return brentq(residual, 66, 125)

    lat = np.arange(-42, -20, 0.05)
    return CubicSpline(lat, [crossing(y) for y in lat])


def gaps(curve, x, y):
    # Get an initial closest point on a dense grid, refine on WGS84 by local quadratics.
    a = np.arange(-42, -20, 0.02)
    sample = np.array(xyz.transform(curve(a), a, np.zeros_like(a))).T
    pts = np.array(xyz.transform(x, y, np.zeros_like(x))).T
    c = a[cKDTree(sample).query(pts)[1]]

    def dist(t):
        return earth.inv(x, y, curve(t), t)[2] / 1000

    for d in (0.02, 0.001, 0.00005):
        l, m, r = [dist(t) ** 2 for t in (c - d, c, c + d)]
        c = np.clip(c + d * (l - r) / (2 * (l + r - 2 * m)), -42, -20)
    return dist(c)


def ships():
    origin = pd.Timestamp("2014-03-08T00:19:29.416Z")
    with duckdb.connect() as db:
        db.execute("SET TIMEZONE='UTC'")
        paths = []
        for name, url, md5 in json.loads(
            Path(__file__).with_name("months.json").read_text()
        ):
            path = src / name
            if not path.exists():
                from urllib.request import urlretrieve

                urlretrieve(url, path)
            with path.open("rb") as stream:
                assert file_digest(stream, "md5").hexdigest() == md5, name
            paths.append(path)
        assert len(paths) == 13
        db.read_parquet([str(p) for p in paths]).create_view("reports")
        reports = db.sql("""select cast(craftID as bigint) as id, decimalLongitude as lon, decimalLatitude as lat,
        eventDate as utc, speed, course from reports where decimalLongitude between 75 and 119
        and decimalLatitude between -48 and -7 and speed>0 and speed<=35 and course>=0 and course<360
        and eventDate between '2013-12-31 18:00:00+00' and '2014-12-31 07:00:00+00' order by id,utc""").df()
    t = (reports.utc - origin).dt.total_seconds()
    reports["day"] = np.rint(t / 86400).astype(int)
    reports["off"] = t - reports.day * 86400
    g = reports[reports.off.abs() <= 21600]
    keys = ["day", "id"]
    v = (
        g[g.off < 0]
        .groupby(keys)
        .tail(1)
        .merge(g[g.off > 0].groupby(keys).head(1), on=keys, suffixes=("1", "2"))
    )
    az, _, d = earth.inv(v.lon1, v.lat1, v.lon2, v.lat2)
    dt = v.off2 - v.off1
    v["lon"], v["lat"], _ = earth.fwd(v.lon1, v.lat1, az, -d * v.off1 / dt)
    v = v[
        (d / dt * 3600 / 1852 <= 30)
        & v.lat.between(-40, -22.198)
        & v.lon.between(81, 111.1)
    ].copy()
    assert v.day.nunique() == 365
    result = {}
    for alt in [0, 10000]:
        curve = arc(alt)
        gap = gaps(curve, v.lon.values, v.lat.values)
        series = (
            pd.DataFrame({"day": v.day, "count": (gap <= 10).astype(int)})
            .groupby("day")
            .sum()
        )
        focus = series.loc[0, "count"]
        lat = np.linspace(-38.5, -29.5, 181)
        result[str(alt)] = dict(
            counts=series["count"].tolist(),
            ring=np.column_stack([curve(lat), lat]).round(6).tolist(),
        )
        print(alt, focus, len(v[v.day == 0]), int((series.drop(0)["count"] >= 2).sum()))
        v[str(alt)] = gap
    result["tracks"] = []
    for i in [252872945, 3759118280]:
        r = v[(v.day == 0) & (v.id == i)].iloc[0]
        dots = reports[(reports.id == i) & (t.abs() < 8 * 3600)]
        item = dict(
            id=str(i),
            obs=[
                [round(float((z.utc - origin).total_seconds()), 3), z.lon, z.lat]
                for z in dots.itertuples()
            ],
            estimate=[round(r.lon, 6), round(r.lat, 6)],
            gaps=[round(r[str(h)], 3) for h in [0, 10000]],
        )
        print(item)
        result["tracks"].append(item)
    write("ships.json", result)


if __name__ == "__main__":
    isabu()
    ships()
