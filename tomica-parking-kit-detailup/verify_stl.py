#!/usr/bin/env python3
"""Dependency-free checks for the exported binary STL files."""

from __future__ import annotations

import glob
import math
import os
import struct
import sys
from collections import Counter


def q(v: tuple[float, float, float]) -> tuple[int, int, int]:
    return tuple(round(x * 100_000) for x in v)


def check(path: str) -> tuple[bool, str]:
    data = open(path, "rb").read()
    if len(data) < 84:
        return False, "file is too short"
    n = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + 50 * n:
        return False, f"unexpected file size for {n} facets"

    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    edges: Counter[tuple[tuple[int, int, int], tuple[int, int, int]]] = Counter()
    degenerate = 0
    volume6 = 0.0

    for i in range(n):
        vals = struct.unpack_from("<12fH", data, 84 + i * 50)
        vs = [tuple(vals[3 + 3 * j : 6 + 3 * j]) for j in range(3)]
        if not all(math.isfinite(x) for v in vs for x in v):
            return False, "non-finite vertex"
        for v in vs:
            for axis in range(3):
                lo[axis] = min(lo[axis], v[axis])
                hi[axis] = max(hi[axis], v[axis])
        a, b, c = vs
        ab = tuple(b[k] - a[k] for k in range(3))
        ac = tuple(c[k] - a[k] for k in range(3))
        cross = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(x * x for x in cross) < 1e-12:
            degenerate += 1
        volume6 += a[0] * (b[1] * c[2] - b[2] * c[1])
        volume6 -= a[1] * (b[0] * c[2] - b[2] * c[0])
        volume6 += a[2] * (b[0] * c[1] - b[1] * c[0])
        for u, v in ((a, b), (b, c), (c, a)):
            edge = tuple(sorted((q(u), q(v))))
            edges[edge] += 1

    bad_edges = sum(1 for count in edges.values() if count != 2)
    size = tuple(hi[i] - lo[i] for i in range(3))
    z_ok = abs(lo[2]) <= 1e-4
    ok = degenerate == 0 and bad_edges == 0 and z_ok and abs(volume6) > 1e-8
    msg = (
        f"facets={n}, size={size[0]:.2f}x{size[1]:.2f}x{size[2]:.2f} mm, "
        f"zmin={lo[2]:.4f}, degenerate={degenerate}, nonmanifold_edges={bad_edges}"
    )
    return ok, msg


def main() -> int:
    paths = sorted(glob.glob("*.stl"))
    if not paths:
        print("No STL files found", file=sys.stderr)
        return 2
    failures = 0
    for path in paths:
        ok, msg = check(path)
        print(f"{'PASS' if ok else 'FAIL'}  {os.path.basename(path):28} {msg}")
        failures += not ok
    print(f"\nChecked {len(paths)} STL files: {len(paths)-failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
