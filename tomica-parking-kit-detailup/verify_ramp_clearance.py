#!/usr/bin/env python3
"""Simulate a low 1/64 car over the piecewise-linear eased ramp profile."""

from __future__ import annotations

import math


RAMP_LENGTH = 382.0
RAMP_RISE = 53.0
TRANSITION = 70.0
STATION_STEP = 5.0

CAR_LENGTH = 72.0
WHEELBASE = 44.0
FRONT_OVERHANG = 14.0
REAR_OVERHANG = 14.0
BUMPER_CLEARANCE = 1.5
REQUIRED_MARGIN = 0.5
LEGAL_MAX_GRADE = 0.17


MAX_SLOPE = RAMP_RISE / (RAMP_LENGTH - TRANSITION)


def exact_elevation(uphill_x: float) -> float:
    """Road height from ground; vertical curves are symmetric parabolas."""
    if uphill_x <= 0:
        return 0.0
    if uphill_x >= RAMP_LENGTH:
        return RAMP_RISE
    s = RAMP_LENGTH - uphill_x  # SCAD coordinate: upper to lower landing
    if s <= TRANSITION:
        drop = MAX_SLOPE * s * s / (2 * TRANSITION)
    elif s <= RAMP_LENGTH - TRANSITION:
        drop = MAX_SLOPE * (s - TRANSITION / 2)
    else:
        remaining = RAMP_LENGTH - s
        drop = RAMP_RISE - MAX_SLOPE * remaining * remaining / (2 * TRANSITION)
    return RAMP_RISE - drop


STATIONS = (
    [i * STATION_STEP for i in range(int(TRANSITION / STATION_STEP) + 1)]
    + [RAMP_LENGTH / 2, RAMP_LENGTH - TRANSITION]
    + [
        RAMP_LENGTH - TRANSITION + i * STATION_STEP
        for i in range(1, int(TRANSITION / STATION_STEP) + 1)
    ]
)
STATIONS = sorted(set(STATIONS))
PROFILE = [(x, exact_elevation(x)) for x in STATIONS]


def road_height(x: float) -> float:
    """Height of the actual 5 mm-faceted printable road surface."""
    if x <= 0:
        return 0.0
    if x >= RAMP_LENGTH:
        return RAMP_RISE
    for (x0, z0), (x1, z1) in zip(PROFILE, PROFILE[1:]):
        if x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    raise AssertionError("profile interpolation failed")


def front_axle_x(rear_x: float) -> float:
    """Solve the front contact point using the true 44 mm axle distance."""
    low = rear_x
    high = rear_x + WHEELBASE
    rear_z = road_height(rear_x)
    for _ in range(50):
        front_x = (low + high) / 2
        distance = math.hypot(front_x - rear_x,
                              road_height(front_x) - rear_z)
        if distance < WHEELBASE:
            low = front_x
        else:
            high = front_x
    return (low + high) / 2


def minimum_body_clearance() -> tuple[float, tuple[float, float, float]]:
    minimum = math.inf
    location = (0.0, 0.0, 0.0)
    rear_x = -CAR_LENGTH
    while rear_x <= RAMP_LENGTH + CAR_LENGTH:
        front_x = front_axle_x(rear_x)
        rear_z = road_height(rear_x)
        slope = (road_height(front_x) - rear_z) / (front_x - rear_x)
        body_x = rear_x - REAR_OVERHANG
        end_x = front_x + FRONT_OVERHANG
        while body_x <= end_x:
            body_z = rear_z + slope * (body_x - rear_x) + BUMPER_CLEARANCE
            clearance = body_z - road_height(body_x)
            if clearance < minimum:
                minimum = clearance
                location = (rear_x, front_x, body_x)
            body_x += 0.25
        rear_x += 0.25
    return minimum, location


def main() -> int:
    minimum, location = minimum_body_clearance()
    average_slope = RAMP_RISE / RAMP_LENGTH
    first_slope = (PROFILE[1][1] - PROFILE[0][1]) / STATION_STEP
    print(f"INFO  reference car: {CAR_LENGTH:.0f} mm long, {WHEELBASE:.0f} mm wheelbase, "
          f"{FRONT_OVERHANG:.0f}/{REAR_OVERHANG:.0f} mm overhang, "
          f"{BUMPER_CLEARANCE:.1f} mm underside clearance")
    print(f"PASS  eased landing length: {TRANSITION:.0f} mm at both ends")
    print(f"PASS  first/last segment: {first_slope*100:.1f}% "
          f"({math.degrees(math.atan(first_slope)):.1f} degrees)")
    print(f"INFO  average ramp grade: {average_slope*100:.1f}% "
          f"({math.degrees(math.atan(average_slope)):.1f} degrees)")
    print(f"INFO  maximum center grade: {MAX_SLOPE*100:.1f}% "
          f"({math.degrees(math.atan(MAX_SLOPE)):.1f} degrees)")
    if MAX_SLOPE > LEGAL_MAX_GRADE + 1e-9:
        print(f"FAIL  maximum center grade exceeds {LEGAL_MAX_GRADE*100:.1f}%")
        return 1
    print(f"PASS  maximum center grade is within {LEGAL_MAX_GRADE*100:.1f}%")
    if minimum < REQUIRED_MARGIN:
        print(f"FAIL  simulated minimum bumper/belly clearance: {minimum:.2f} mm "
              f"< {REQUIRED_MARGIN:.2f} mm at {location}")
        return 1
    print(f"PASS  simulated minimum bumper/belly clearance: {minimum:.2f} mm "
          f">= {REQUIRED_MARGIN:.2f} mm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
