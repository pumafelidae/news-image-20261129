#!/usr/bin/env python3
"""Build map.svg for The Global Ledger, Sunday 29 November 2026.

Reads Natural Earth 110m land GeoJSON and writes an equirectangular
world map as a 320x170 SVG, the same projection the front page pins use:
  x = (lon + 180) * 320 / 360
  y = 20 + (85 - lat) * 320 / 360
Latitude is clamped to [-60, 85]; Antarctica below the cut-off is dropped.
Run from the repository root: python3 gen_map.py
"""

import json
from pathlib import Path

GEO = Path("/tmp/ne_110m_land.geojson")
OUT = Path(__file__).resolve().parent / "map.svg"
S = 320.0 / 360.0
Y0 = 20.0


def project(lon, lat):
    lat = max(-60.0, min(85.0, lat))
    x = (lon + 180.0) * S
    y = Y0 + (85.0 - lat) * S
    return round(x, 1), round(y, 1)


def ring_path(ring):
    pts = [project(lon, lat) for lon, lat in ring]
    ded = [pts[0]]
    for p in pts[1:]:
        if p != ded[-1]:
            ded.append(p)
    if len(ded) < 3:
        return ""
    return "M" + " L".join(f"{x},{y}" for x, y in ded) + " Z"


def main():
    data = json.loads(GEO.read_text())
    parts = []
    kept = 0
    for feat in data["features"]:
        bbox = feat.get("bbox") or []
        if bbox and bbox[3] < -58:
            continue
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        else:
            continue
        kept += 1
        for poly in polys:
            for ring in poly:
                d = ring_path(ring)
                if d:
                    parts.append(d)
    path_d = " ".join(parts)
    svg = (
        '<svg viewBox="0 0 320 170" width="320" height="170" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<rect x="0" y="0" width="320" height="170" fill="#dce7e2"/>'
        f'<path d="{path_d}" fill="#75855f" fill-rule="evenodd" '
        'stroke="#5d6d4c" stroke-width="0.4"/></svg>'
    )
    OUT.write_text(svg)
    print(f"features kept: {kept}")
    print(f"rings: {len(parts)}")
    print(f"svg bytes: {len(svg)}")


if __name__ == "__main__":
    main()
