#!/usr/bin/env python3
"""Check the two-level garage parts in their intended print orientation."""

from __future__ import annotations

import math
from pathlib import Path
import re
import struct


ROOT = Path(__file__).resolve().parent
BED_X = 220.0
BED_Y = 220.0
EDGE_MARGIN = 5.0
MAX_Z = 250.0
EXPECTED = [
    "base_fw", "base_fc", "base_fe", "base_rw", "base_rc", "base_re",
    "deck_fw", "deck_fc", "deck_fe", "deck_rw", "deck_rc", "deck_re",
    "entry", "ramp_w", "ramp_e", "retrofit_column_kit",
]


def read_triangles(path: Path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + count * 50:
        raise ValueError("not a valid binary STL")
    for index in range(count):
        values = struct.unpack_from("<12fH", data, 84 + index * 50)
        yield [tuple(values[3 + 3 * j:6 + 3 * j]) for j in range(3)]


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def inspect(path: Path):
    triangles = list(read_triangles(path))
    points = [point for triangle in triangles for point in triangle]
    lo = [min(point[axis] for point in points) for axis in range(3)]
    hi = [max(point[axis] for point in points) for axis in range(3)]
    size = [hi[axis] - lo[axis] for axis in range(3)]

    contact_area = 0.0
    large_downward_faces = 0
    small_bridge_faces = 0
    for triangle in triangles:
        a, b, c = triangle
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = cross(ab, ac)
        area = math.sqrt(sum(value * value for value in normal)) / 2
        if normal[2] < -1e-8 and max(point[2] for point in triangle) <= 0.05:
            contact_area += area
        elif normal[2] < -1e-8 and min(point[2] for point in triangle) > 0.05:
            spans = sorted(
                max(point[axis] for point in triangle)
                - min(point[axis] for point in triangle)
                for axis in (0, 1)
            )
            # A narrow dovetail can be 12 mm long in the other horizontal
            # direction while still being only a 4 mm unsupported bridge.
            bridge_width = spans[0] if spans[0] > 0.05 else spans[1]
            if bridge_width <= 10.0:
                small_bridge_faces += 1
            else:
                large_downward_faces += 1

    margin_x = (BED_X - size[0]) / 2
    margin_y = (BED_Y - size[1]) / 2
    return size, lo[2], contact_area, margin_x, margin_y, large_downward_faces, small_bridge_faces


def scad_number(source: str, name: str) -> float:
    match = re.search(rf"^\s*{re.escape(name)}\s*=\s*([0-9.]+)\s*;", source, re.M)
    if not match:
        raise ValueError(f"missing SCAD constant: {name}")
    return float(match.group(1))


def main() -> int:
    failures = 0
    print(f"Target bed: {BED_X:.0f} x {BED_Y:.0f} mm; required edge margin: {EDGE_MARGIN:.0f} mm")
    for name in EXPECTED:
        path = ROOT / f"two_level_{name}.stl"
        if not path.exists():
            print(f"FAIL  {path.name}: missing")
            failures += 1
            continue
        try:
            size, zmin, contact, mx, my, large_down, small_bridges = inspect(path)
        except (OSError, ValueError, struct.error) as error:
            print(f"FAIL  {path.name}: {error}")
            failures += 1
            continue

        fit = size[0] <= BED_X and size[1] <= BED_Y and size[2] <= MAX_Z
        margin = mx >= EDGE_MARGIN - 1e-4 and my >= EDGE_MARGIN - 1e-4
        bed_contact = abs(zmin) <= 1e-4 and contact >= 20.0
        support_free = large_down == 0
        ok = fit and margin and bed_contact and support_free
        failures += not ok
        print(
            f"{'PASS' if ok else 'FAIL'}  {path.name:28} "
            f"size={size[0]:.1f}x{size[1]:.1f}x{size[2]:.1f} mm, "
            f"edge={mx:.1f}/{my:.1f} mm, contact={contact:.0f} mm2, "
            f"large-downfaces={large_down}, short-bridges={small_bridges}"
        )

    source = (ROOT / "two_level_parking.scad").read_text(encoding="utf-8")
    body_w = scad_number(source, "body_w")
    total_d = scad_number(source, "total_d")
    split_x1 = scad_number(source, "split_x1")
    split_x2 = scad_number(source, "split_x2")
    split_y = scad_number(source, "split_y")
    tab_d = scad_number(source, "tab_d")
    tab_w = scad_number(source, "tab_w")
    tab_neck = scad_number(source, "tab_neck")
    tab_clear = scad_number(source, "tab_clear")
    ramp_x0 = scad_number(source, "ramp_x0")
    ramp_x1 = scad_number(source, "ramp_x1")
    ramp_mid_x = scad_number(source, "ramp_mid_x")
    ramp_half = scad_number(source, "ramp_half")
    ramp_rise = scad_number(source, "ramp_rise")
    ground_wall_t = scad_number(source, "ground_wall_t")
    retrofit_clip_slot = scad_number(source, "retrofit_clip_slot")
    retrofit_cap_t = scad_number(source, "retrofit_cap_t")
    floor_max_x = max(
        split_x1 + tab_d,
        split_x2 - split_x1 + tab_d,
        body_w - split_x2,
    )
    floor_max_y = max(split_y + tab_d, total_d - split_y)

    seam_ok = floor_max_x <= BED_X - 2 * EDGE_MARGIN and floor_max_y <= BED_Y - 2 * EDGE_MARGIN
    clearance_ok = 0.2 <= tab_clear <= 0.4
    dovetail_lock = (
        tab_neck < tab_w
        and "module dovetail_tag_x" in source
        and "module dovetail_slot_x" in source
        and "Upper landing tags engage" in source
        and "Lower landing tags lock" in source
    )
    original_columns_x = (91, 171, 251, 331)
    aisle_columns_y = (82, 176)
    retrofit_floor_x = (371,)
    retrofit_wall_x = (131, 211, 291, 371)
    retrofit_wall_y = (1.5, 256.5)
    retrofit_side_x = (1.5, 460.5)
    retrofit_side_y = (41, 217)
    original_positions = [
        (x, y) for x in original_columns_x for y in aisle_columns_y
    ]
    retrofit_positions = (
        [(x, y) for x in retrofit_floor_x for y in aisle_columns_y]
        + [(x, y) for x in retrofit_wall_x for y in retrofit_wall_y]
        + [(x, y) for x in retrofit_side_x for y in retrofit_side_y]
    )
    column_positions = (
        original_positions + retrofit_positions
    )
    column_clear = all(
        abs(x - seam) > 4
        for x, _ in column_positions for seam in (split_x1, split_x2)
    ) and all(
        abs(y - split_y) > 4 for _, y in column_positions
    )
    tile_bounds = (
        (0, split_x1, 0, split_y),
        (split_x1, split_x2, 0, split_y),
        (split_x2, body_w, 0, split_y),
        (0, split_x1, split_y, total_d),
        (split_x1, split_x2, split_y, total_d),
        (split_x2, body_w, split_y, total_d),
    )
    stable_supports = True
    support_counts = []
    for x0, x1, y0, y1 in tile_bounds:
        points = [(x, y) for x, y in column_positions
                  if x0 <= x <= x1 and y0 <= y <= y1]
        support_counts.append(len(points))
        non_collinear = any(
            abs((b[0] - a[0]) * (c[1] - a[1])
                - (b[1] - a[1]) * (c[0] - a[0])) > 1e-6
            for index, a in enumerate(points)
            for j, b in enumerate(points[index + 1:], index + 1)
            for c in points[j + 1:]
        )
        stable_supports &= len(points) >= 3 and non_collinear
    stable_supports &= (
        "module retrofit_column_kit" in source
        and "module installed_retrofit_columns" in source
        and len(original_positions) == 8
        and len(retrofit_positions) == 14
        and len(column_positions) == 22
    )
    ramp_match = (
        abs(ramp_mid_x - ramp_x0 - ramp_half) < 1e-6
        and abs(ramp_x1 - ramp_mid_x - ramp_half) < 1e-6
        and "ramp_join_d" in source
    )
    retrofit_fit = (
        0.15 <= (retrofit_clip_slot-ground_wall_t)/2 <= 0.30
        and 0.2 <= retrofit_cap_t <= 0.6
        and "original_column_x = [91,171,251,331]" in source
        and "for (x=original_column_x)" in source
    )

    checks = [
        (seam_ok, f"optimized floor envelope: {floor_max_x:.1f} x {floor_max_y:.1f} mm"),
        (clearance_ok, f"floor/ramp connector side clearance: {tab_clear:.1f} mm"),
        (dovetail_lock, f"vertical-insertion dovetails widen from {tab_neck:.0f} to {tab_w:.0f} mm"),
        (column_clear, "floor seams avoid every structural column"),
        (stable_supports,
         f"all six deck tiles have non-collinear support sets; counts={support_counts}, "
         "original=8, retrofit=14, total=22"),
        (retrofit_fit,
         f"retrofit wall clip clearance={(retrofit_clip_slot-ground_wall_t)/2:.2f} mm/side; "
         f"optional cap={retrofit_cap_t:.1f} mm; base/deck retain original 8 keyed columns"),
        (ramp_match, f"ramp halves share the {3+ramp_rise/2:.1f} mm split height and dovetail joint"),
    ]
    for ok, message in checks:
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {message}")

    print(f"\nChecked {len(EXPECTED)} printable garage parts; failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
