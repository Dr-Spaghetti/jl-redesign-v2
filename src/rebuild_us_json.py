#!/usr/bin/env python3
"""Rebuild us.json city points from a real gazetteer, keep the existing land path.

Sources ($0, public):
  - U.S. Census Bureau 2024 National Places Gazetteer
  - kelvins/US-Cities-Database (city, state, lat, lng)

Drops named fake/wrong points and other unsourced sub-market labels.
Reprojects remaining cities with a RANSAC affine fit from lon/lat onto the
existing 960x604 land path (so the coastline stays exactly as designed).
"""
from __future__ import annotations
import csv, json, math, re, zipfile
from pathlib import Path

ROOT = Path("/workspace/jl-redesign")
OLD = ROOT / "site-v2/assets/data/us.json"
OUT_SRC = ROOT / "src/data/us.json"
OUT_SITE = ROOT / "site-v2/assets/data/us.json"
OUT_SVG = ROOT / "audit/us-map.svg"
LOG = ROOT / "src/data/us-json-rebuild-log.json"
KELVINS = Path("/tmp/geo/uscities.csv")
GAZ_ZIP = Path("/tmp/geo/gaz.zip")

# Explicit drops from the AI Studio audit (wrong state, neighborhoods, typo).
DROP_EXACT = {
    "Tribeca, NJ",
    "Camp Creek, GA",
    "Windermere, GA",
    "North Loop Houston, TX",
    "Midtown Atlanta, GA",
    "Central Tucson, AZ",
    "Downtown Houston, TX",  # same class of unsourced sub-market as North Loop
    "Buckhead, GA",          # Atlanta neighborhood, not a census place
    "Manhattan, NY",         # NYC borough; duplicates "New York, NY" (1.7px apart)
}

# Labels that are neighborhoods / marketing sub-markets, not cities.
SUBMARKET_RE = re.compile(
    r"^(North Loop|South Loop|Midtown|Downtown|Uptown|Central|Greater|Greater Metro)\b",
    re.I,
)

LSAD_SUFFIX = re.compile(
    r"\s+(city|town|village|CDP|municipality|borough|census designated place)$",
    re.I,
)
ST_DOT = re.compile(r"\bst\.?\s+", re.I)
FT_DOT = re.compile(r"\bft\.?\s+", re.I)
MT_DOT = re.compile(r"\bmt\.?\s+", re.I)

# Manual lon/lat for well-known places the gazetteer may list under a different name.
MANUAL = {
    "New York, NY": (-74.0060, 40.7128),
    "Brooklyn, NY": (-73.9442, 40.6782),
    "Queens, NY": (-73.7949, 40.7282),
    "Bronx, NY": (-73.8648, 40.8448),
    "Staten Island, NY": (-74.1502, 40.5795),
    "Washington, DC": (-77.0369, 38.9072),
    "Manhattan, NY": (-73.9712, 40.7831),
    "Summerlin, NV": (-115.3324, 36.1242),  # Census: Summerlin South CDP
}


def norm_name(s: str) -> str:
    s = s.strip()
    s = LSAD_SUFFIX.sub("", s)
    s = s.replace(".", "")
    s = s.replace("'", "")
    s = s.replace("-", " ")
    s = ST_DOT.sub("saint ", s)
    s = FT_DOT.sub("fort ", s)
    s = MT_DOT.sub("mount ", s)
    s = re.sub(r"\s+", " ", s)
    return s.lower()

def compact(s: str) -> str:
    return re.sub(r"\s+", "", norm_name(s))


def load_gazetteer():
    """Return dict[(norm_city, ST)] -> (lon, lat).

    Later writes win: Census CDPs, then incorporated places, then kelvins
    city-center coordinates. Census INTPT for San Francisco is pulled west by
    the Farallon Islands; kelvins is the city-center pin we want.
    """
    geo = {}

    def put(city, st, lon, lat):
        st = st.strip().upper()
        geo[(norm_name(city), st)] = (lon, lat)
        geo[(compact(city), st)] = (lon, lat)

    with zipfile.ZipFile(GAZ_ZIP) as z:
        name = z.namelist()[0]
        with z.open(name) as raw:
            text = raw.read().decode("latin-1")
    lines = text.splitlines()
    header = [h.strip() for h in lines[0].split("\t")]
    inc, cdp = [], []
    for line in lines[1:]:
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) < len(header):
            continue
        row = dict(zip(header, parts))
        st = row["USPS"].strip().upper()
        place = LSAD_SUFFIX.sub("", row["NAME"].strip()).strip()
        lsad = row.get("LSAD", "").strip()
        try:
            lat, lon = float(row["INTPTLAT"]), float(row["INTPTLONG"])
        except (ValueError, KeyError):
            continue
        if lsad == "57" or row["NAME"].strip().endswith(" CDP"):
            cdp.append((place, st, lon, lat))
        else:
            inc.append((place, st, lon, lat))
    for place, st, lon, lat in cdp:
        put(place, st, lon, lat)
    for place, st, lon, lat in inc:
        put(place, st, lon, lat)
    with KELVINS.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            st = row["STATE_CODE"].strip().upper()
            city = row["CITY"].strip()
            try:
                lat, lon = float(row["LATITUDE"]), float(row["LONGITUDE"])
            except ValueError:
                continue
            put(city, st, lon, lat)
    return geo



def lookup(geo, label: str):
    if label in MANUAL:
        return MANUAL[label], "manual"
    if ", " not in label:
        return None, None
    city, st = label.rsplit(", ", 1)
    st = st.strip().upper()
    key = (norm_name(city), st)
    if key in geo:
        return geo[key], "gazetteer"
    keyc = (compact(city), st)
    if keyc in geo:
        return geo[keyc], "gazetteer-compact"
    # try dropping a leading direction+place that still matches a city
    alt = re.sub(r"^(north|south|east|west|new)\s+", "", city, flags=re.I)
    if alt != city and (norm_name(alt), st) in geo:
        return geo[(norm_name(alt), st)], "gazetteer-stripped"
    return None, None


def albers_xy(lon, lat, lon0=-96.0, lat0=37.5, lat1=29.5, lat2=45.5):
    """Albers equal-area (USGS CONUS standard parallels), metres around origin."""
    def rad(d):
        return d * math.pi / 180.0
    phi1, phi2, phi0, lam0 = map(rad, (lat1, lat2, lat0, lon0))
    phi, lam = rad(lat), rad(lon)
    n = 0.5 * (math.sin(phi1) + math.sin(phi2))
    C = math.cos(phi1) ** 2 + 2 * n * math.sin(phi1)
    def rho(phi):
        return math.sqrt(C - 2 * n * math.sin(phi)) / n
    theta = n * (lam - lam0)
    x = rho(phi) * math.sin(theta)
    y = rho(phi0) - rho(phi) * math.cos(theta)
    # approximate earth radius so numbers are in metres
    R = 6378137.0
    return x * R, y * R


def fit_affine(src, dst, residual_cut=80.0, rounds=3):
    """Least-squares affine x' = a x + b y + c; y' = d x + e y + f, with residual trim."""
    pts = list(zip(src, dst))
    keep = pts
    coef = None
    for _ in range(rounds):
        coef = _lstsq_affine([s for s, _ in keep], [d for _, d in keep])
        resid = []
        for (x, y), (X, Y) in pts:
            px, py = apply_affine(coef, x, y)
            resid.append(math.hypot(px - X, py - Y))
        med = sorted(resid)[len(resid) // 2]
        cut = max(residual_cut, 2.5 * med)
        keep = [pts[i] for i, r in enumerate(resid) if r <= cut]
        if len(keep) < 8:
            keep = pts
            coef = _lstsq_affine([s for s, _ in keep], [d for _, d in keep])
            break
    return coef, keep, resid


def _lstsq_affine(src, dst):
    # Solve 6-param affine with normal equations (no numpy required).
    # For each point: [x y 1 0 0 0; 0 0 0 x y 1] [a b c d e f]^T = [X; Y]
    # Accumulate ATA (6x6) and ATb.
    ATA = [[0.0] * 6 for _ in range(6)]
    ATb = [0.0] * 6
    for (x, y), (X, Y) in zip(src, dst):
        rows = (
            ([x, y, 1, 0, 0, 0], X),
            ([0, 0, 0, x, y, 1], Y),
        )
        for arow, b in rows:
            for i in range(6):
                ATb[i] += arow[i] * b
                for j in range(6):
                    ATA[i][j] += arow[i] * arow[j]
    return _solve(ATA, ATb)


def _solve(A, b):
    # Gaussian elimination with partial pivot
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        if abs(M[i][i]) < 1e-12:
            raise RuntimeError("singular affine fit")
        f = M[i][i]
        for j in range(i, n + 1):
            M[i][j] /= f
        for r in range(n):
            if r == i:
                continue
            f = M[r][i]
            for j in range(i, n + 1):
                M[r][j] -= f * M[i][j]
    return [M[i][n] for i in range(n)]


def apply_affine(coef, x, y):
    a, b, c, d, e, f = coef
    return a * x + b * y + c, d * x + e * y + f


def main():
    old = json.loads(OLD.read_text())
    cities_in = old["cities"]
    geo = load_gazetteer()
    print(f"gazetteer keys: {len(geo)}")

    dropped, kept, unresolved = [], [], []
    matched = []  # (label, lon, lat, oldx, oldy, src)
    for x, y, label in cities_in:
        if label in DROP_EXACT or SUBMARKET_RE.search(label.split(",")[0].strip() if "," in label else label):
            dropped.append({"name": label, "reason": "fake-or-submarket", "old": [x, y]})
            continue
        hit, src = lookup(geo, label)
        if not hit:
            dropped.append({"name": label, "reason": "not-in-gazetteer", "old": [x, y]})
            unresolved.append(label)
            continue
        lon, lat = hit
        matched.append((label, lon, lat, x, y, src))

    # Fit using Albers metres -> existing svg xy, trim outliers (e.g. old Burbank).
    src = [albers_xy(lon, lat) for _, lon, lat, *_ in matched]
    dst = [(x, y) for *_, x, y, _ in matched]
    coef, inliers, resid = fit_affine(src, dst)
    residuals = []
    for label, lon, lat, ox, oy, srcname in matched:
        px, py = apply_affine(coef, *albers_xy(lon, lat))
        r = math.hypot(px - ox, py - oy)
        residuals.append((r, label, ox, oy, px, py, srcname, lon, lat))

    residuals.sort(reverse=True)
    med = sorted(r[0] for r in residuals)[len(residuals)//2]
    print(f"matched {len(matched)}  dropped {len(dropped)}  residual median {med:.1f}px  worst {residuals[0][0]:.1f}px {residuals[0][1]}")

    out_cities = []
    for r, label, ox, oy, px, py, srcname, lon, lat in sorted(residuals, key=lambda t: t[1]):
        # use projected coords (not the old possibly-wrong ones)
        out_cities.append([round(px, 1), round(py, 1), label])
        kept.append({
            "name": label, "lon": lon, "lat": lat, "xy": [round(px, 1), round(py, 1)],
            "old": [ox, oy], "delta_px": round(r, 1), "source": srcname,
        })

    # Dedup exact same label if any
    seen = {}
    uniq = []
    for rec in out_cities:
        if rec[2] in seen:
            continue
        seen[rec[2]] = True
        uniq.append(rec)
    out_cities = uniq

    payload = {"w": old["w"], "h": old["h"], "land": old["land"], "cities": out_cities}
    OUT_SRC.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    OUT_SRC.write_text(text)
    OUT_SITE.parent.mkdir(parents=True, exist_ok=True)
    OUT_SITE.write_text(text)

    # Refresh audit SVG circles so build_map() stays consistent if used.
    if OUT_SVG.exists():
        svg = OUT_SVG.read_text()
        # replace existing circle group; keep land path
        circ = "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8"><title>{label}</title></circle>'
            for x, y, label in out_cities
        )
        new, n = re.subn(
            r'(<g class="dots">)(.*?)(</g>)',
            lambda m: m.group(1) + circ + m.group(3),
            svg,
            count=1,
            flags=re.S,
        )
        if n:
            OUT_SVG.write_text(new)
        else:
            # try any circle cluster
            new, n = re.subn(
                r'(<circle cx="[\d.]+" cy="[\d.]+" r="[\d.]+"><title>[^<]+</title></circle>\s*)+',
                circ,
                svg,
                count=1,
            )
            if n:
                OUT_SVG.write_text(new)
            else:
                print("WARN: could not patch us-map.svg circles")

    log = {
        "source": [
            "U.S. Census Bureau 2024 National Places Gazetteer",
            "kelvins/US-Cities-Database",
            "manual lon/lat for NYC boroughs and Washington, DC when needed",
        ],
        "old_count": len(cities_in),
        "new_count": len(out_cities),
        "dropped": dropped,
        "residual_median_px": round(med, 2),
        "worst10": [
            {"name": r[1], "delta_px": round(r[0], 1), "old": [r[2], r[3]], "new": [round(r[4], 1), round(r[5], 1)]}
            for r in residuals[:10]
        ],
        "anchors": {
            name: next(([c[0], c[1]] for c in out_cities if c[2] == name), None)
            for name in [
                "Los Angeles, CA", "San Francisco, CA", "Burbank, CA", "New York, NY",
                "Brooklyn, NY", "Atlanta, GA", "Miami, FL", "Chicago, IL",
                "Houston, TX", "Dallas, TX", "Phoenix, AZ", "Seattle, WA", "Denver, CO",
            ]
        },
    }
    LOG.write_text(json.dumps(log, indent=2))
    print(f"wrote {len(out_cities)} cities -> {OUT_SRC}")
    print("dropped:")
    for d in dropped:
        print(f"  - {d['name']} ({d['reason']})")
    print("anchors:")
    for k, v in log["anchors"].items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
