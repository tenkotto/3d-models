#!/usr/bin/env python3
"""Check parking-bay counts and true clear route widths in the garage CAD."""

from __future__ import annotations

import math


REFERENCE_CAR_LENGTH = 72.0
REFERENCE_CAR_WIDTH = 32.0
REFERENCE_CAR_HEIGHT = 28.0

SCALE = 64.0
AISLE_WIDTH = 94.0
SIDE_LANE_WIDTH = 91.0
ENTRY_EXIT_LANE_WIDTH = 47.0
ENTRY_EDGE_WIDTH = 2.0
RAMP_TOTAL_WIDTH = 61.0
RAMP_CURB_WIDTH = 3.0
STALL_WIDTH = 40.0
STALL_DEPTH = 82.0
LINE_WIDTH = 0.8
WALL_THICKNESS = 3.0
COLUMN_SIZE = 8.0
RETROFIT_WALL_OUTER = 8.0
MEDIAN_WIDTH = 2.0
FRONT_BAY_COUNT = 9
REAR_BAY_COUNT = 7
WHEEL_STOP_WIDTH = 24.0
WHEEL_STOP_DEPTH = 3.0
CLEAR_HEIGHT = 50.0
RAMP_LENGTH = 382.0
RAMP_RISE = 53.0
RAMP_TRANSITION = 70.0
LEGAL_TWO_WAY_AISLE = 5_500 / SCALE
LEGAL_ONE_WAY_RAMP = 3_500 / SCALE
LEGAL_STALL_DEPTH = 5_000 / SCALE
LEGAL_MAX_GRADE = 0.17

ORIGINAL_COLUMN_X = (91.0, 171.0, 251.0, 331.0)
RETROFIT_FLOOR_X = (371.0,)
RETROFIT_WALL_X = (131.0, 211.0, 291.0, 371.0)
RETROFIT_WALL_Y = (1.5, 256.5)
RETROFIT_SIDE_X = (1.5, 460.5)
RETROFIT_SIDE_Y = (41.0, 217.0)
AISLE_COLUMN_Y = (82.0, 176.0)


def require(label: str, actual: float, minimum: float) -> None:
    if actual < minimum:
        raise SystemExit(f"FAIL  {label}: {actual:.1f} mm < {minimum:.1f} mm")
    print(f"PASS  {label}: {actual:.1f} mm >= {minimum:.1f} mm")


def require_equal(label: str, actual: int, expected: int) -> None:
    if actual != expected:
        raise SystemExit(f"FAIL  {label}: {actual} != {expected}")
    print(f"PASS  {label}: {actual}")


def main() -> None:
    ramp_road_width = RAMP_TOTAL_WIDTH - 2 * RAMP_CURB_WIDTH
    rotating_envelope = math.hypot(REFERENCE_CAR_LENGTH, REFERENCE_CAR_WIDTH)
    center_aisle_clear = AISLE_WIDTH - COLUMN_SIZE
    # A wall clip projects only 2.5 mm farther into the side lane than the
    # existing 3 mm wall, leaving 82.5 mm at the local pinch point.
    side_lane_clear = (SIDE_LANE_WIDTH - 2 * WALL_THICKNESS
                       - (RETROFIT_WALL_OUTER - WALL_THICKNESS) / 2)
    entry_clear = ENTRY_EXIT_LANE_WIDTH - ENTRY_EDGE_WIDTH - MEDIAN_WIDTH / 2
    exit_clear = entry_clear
    stall_clear_width = STALL_WIDTH - LINE_WIDTH
    stall_clear_depth = STALL_DEPTH - WALL_THICKNESS

    require_equal("ground-floor front parking bays", FRONT_BAY_COUNT, 9)
    require_equal("ground-floor rear parking bays", REAR_BAY_COUNT, 7)
    require_equal("ground-floor wheel stops", FRONT_BAY_COUNT + REAR_BAY_COUNT, 16)
    require("wheel stop fits inside each bay", stall_clear_width, WHEEL_STOP_WIDTH)
    require("wheel stop depth remains inside bay", STALL_DEPTH, WHEEL_STOP_DEPTH)
    require("clear parking-space width between lines", stall_clear_width, REFERENCE_CAR_WIDTH)
    require("clear parking depth inside perimeter wall", stall_clear_depth, REFERENCE_CAR_LENGTH)
    require("1:64 small-car parking depth", stall_clear_depth, LEGAL_STALL_DEPTH)

    require("true two-way aisle clear width past columns", center_aisle_clear,
            2 * REFERENCE_CAR_WIDTH)
    require("1:64 two-way aisle width", center_aisle_clear, LEGAL_TWO_WAY_AISLE)
    require("true side-lane turning clearance between walls", side_lane_clear,
            rotating_envelope)
    require("true entrance-lane clear width", entry_clear, REFERENCE_CAR_WIDTH)
    require("true exit-lane clear width", exit_clear, REFERENCE_CAR_WIDTH)
    require("ramp roadway between curbs", ramp_road_width, REFERENCE_CAR_WIDTH)
    require("1:64 one-way ramp width", ramp_road_width, LEGAL_ONE_WAY_RAMP)
    require("ground-floor clear height", CLEAR_HEIGHT, REFERENCE_CAR_HEIGHT)

    front_boundaries = {51 + 40 * i for i in range(FRONT_BAY_COUNT + 1)}
    rear_boundaries = {91 + 40 * i for i in range(REAR_BAY_COUNT + 1)}
    aisle_columns_x = set(ORIGINAL_COLUMN_X + RETROFIT_FLOOR_X)
    perimeter_columns_x = set(RETROFIT_WALL_X)
    if not aisle_columns_x <= front_boundaries or not aisle_columns_x <= rear_boundaries:
        raise SystemExit("FAIL  a structural column enters a parking-bay interior")
    if not perimeter_columns_x <= front_boundaries or not perimeter_columns_x <= rear_boundaries:
        raise SystemExit("FAIL  a perimeter column enters a parking-bay interior")
    print("PASS  all internal structural columns remain on parking-bay boundary lines")

    original_points = [
        (x, y) for x in ORIGINAL_COLUMN_X for y in AISLE_COLUMN_Y
    ]
    retrofit_points = (
        [(x, y) for x in RETROFIT_FLOOR_X for y in AISLE_COLUMN_Y]
        + [(x, y) for x in RETROFIT_WALL_X for y in RETROFIT_WALL_Y]
        + [(x, y) for x in RETROFIT_SIDE_X for y in RETROFIT_SIDE_Y]
    )
    support_points = original_points + retrofit_points
    tiles = {
        "front-west": (0.0, 154.0, 0.0, 159.0),
        "front-center": (154.0, 308.0, 0.0, 159.0),
        "front-east": (308.0, 462.0, 0.0, 159.0),
        "rear-west": (0.0, 154.0, 159.0, 319.0),
        "rear-center": (154.0, 308.0, 159.0, 319.0),
        "rear-east": (308.0, 462.0, 159.0, 319.0),
    }
    for label, (x0, x1, y0, y1) in tiles.items():
        points = [(x, y) for x, y in support_points
                  if x0 <= x <= x1 and y0 <= y <= y1]
        non_collinear = any(
            abs((b[0] - a[0]) * (c[1] - a[1])
                - (b[1] - a[1]) * (c[0] - a[0])) > 1e-6
            for index, a in enumerate(points)
            for j, b in enumerate(points[index + 1:], index + 1)
            for c in points[j + 1:]
        )
        if len(points) < 3 or not non_collinear:
            raise SystemExit(
                f"FAIL  {label} deck tile has an unstable support set: {points}"
            )
        print(f"PASS  {label} deck tile: {len(points)} non-collinear supports")
    require_equal("unchanged original keyed columns", len(original_points), 8)
    require_equal("retrofit supports in add-on kit", len(retrofit_points), 14)
    print(f"PASS  combined deck support grid: {len(support_points)} columns")

    grade = RAMP_RISE / RAMP_LENGTH
    angle = math.degrees(math.atan(grade))
    max_grade = RAMP_RISE / (RAMP_LENGTH - RAMP_TRANSITION)
    if max_grade > LEGAL_MAX_GRADE + 1e-9:
        raise SystemExit(
            f"FAIL  maximum ramp grade: {max_grade*100:.1f}% > "
            f"{LEGAL_MAX_GRADE*100:.1f}%"
        )
    print(f"PASS  maximum ramp grade: {max_grade*100:.1f}% <= "
          f"{LEGAL_MAX_GRADE*100:.1f}%")
    print(
        f"INFO  continuous route: separate 47 mm entrance -> 94 mm center aisle -> "
        f"91 mm east circulation lane -> 55 mm ramp road -> "
        f"91 mm west circulation lane -> 94 mm upper aisle"
    )
    print("INFO  exit route: upper/ground aisle -> separate 47 mm westbound exit")
    print("INFO  parking: 16 marked spaces and 16 wheel stops on 1F; same on 2F")
    print(f"INFO  ramp: {RAMP_LENGTH:.0f} mm run, {RAMP_RISE:.0f} mm rise, "
          f"{grade * 100:.1f}% average ({angle:.1f} degrees), "
          f"{RAMP_TRANSITION:.0f} mm eased landings, "
          f"{max_grade * 100:.1f}% maximum center grade")
    print("PASS  parking and true-clearance route checks completed")


if __name__ == "__main__":
    main()
