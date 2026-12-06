#!/usr/bin/env python3
"""Create a dependency-free isometric SVG from the assembled 3MF."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "two_level_assembly.3mf")
OUTPUT = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "two_level_overview.svg")
GROUND_PREVIEW = "ground_preview" in SOURCE.stem
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def unit(v: tuple[float, float, float]) -> tuple[float, float, float]:
    length = math.sqrt(sum(x * x for x in v))
    return tuple(x / length for x in v)


def dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return sum(a[i] * b[i] for i in range(3))


def cross(a: tuple[float, float, float], b: tuple[float, float, float]):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


with zipfile.ZipFile(SOURCE) as archive:
    model = ET.fromstring(archive.read("3D/3dmodel.model"))

vertices = [
    tuple(float(v.get(k)) for k in ("x", "y", "z"))
    for v in model.findall(".//m:vertex", NS)
]
colors = [
    b.get("displaycolor", "#D0D0D0")[:7]
    for b in model.findall(".//m:base", NS)
]
faces = [
    (tuple(int(t.get(k)) for k in ("v1", "v2", "v3")), int(t.get("p1", "0")))
    for t in model.findall(".//m:triangle", NS)
]

# The uncovered ground floor uses a near-plan view so every bay and route can be
# inspected.  The complete assembly keeps the finished-concept presentation.
view = unit((0.0, -0.18, 1.0) if GROUND_PREVIEW else (-0.72, -0.90, 0.78))
right = unit((1.0, 0.0, 0.0) if GROUND_PREVIEW else (0.90, -0.72, 0.0))
# Screen-up must have a positive Z component.  The former cross-product order
# inverted the vertical axis and made the finished garage appear upside down.
up = unit(cross(view, right))
light = unit((-0.4, -0.7, 1.0))

raw = [(dot(v, right), dot(v, up)) for v in vertices]
min_x = min(p[0] for p in raw)
max_x = max(p[0] for p in raw)
min_y = min(p[1] for p in raw)
max_y = max(p[1] for p in raw)
scale = min(1400 / (max_x - min_x), 590 / (max_y - min_y))


def project(index: int) -> tuple[float, float]:
    x, y = raw[index]
    return (100 + (x - min_x) * scale, 120 + (max_y - y) * scale)


def shade(color: str, amount: float) -> str:
    rgb = [int(color[i : i + 2], 16) for i in (1, 3, 5)]
    rgb = [max(0, min(255, round(c * amount))) for c in rgb]
    return "#" + "".join(f"{c:02x}" for c in rgb)


polygons = []
for indices, color_index in faces:
    a, b, c = (vertices[i] for i in indices)
    normal = cross(tuple(b[i] - a[i] for i in range(3)),
                   tuple(c[i] - a[i] for i in range(3)))
    if dot(normal, view) <= 0:
        continue
    normal = unit(normal)
    illumination = 0.62 + 0.38 * max(0.0, dot(normal, light))
    depth = sum(dot(vertices[i], view) for i in indices) / 3
    points = " ".join(f"{x:.1f},{y:.1f}" for x, y in map(project, indices))
    base = colors[color_index] if color_index < len(colors) else "#D0D0D0"
    polygons.append((depth, points, shade(base, illumination)))

polygons.sort(key=lambda item: item[0])

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">',
    '<rect width="1600" height="1000" fill="#edf0ed"/>',
]
for _, points, color in polygons:
    svg.append(f'<polygon points="{points}" fill="{color}" stroke="#3c4448" stroke-width="0.22" stroke-linejoin="round"/>')

svg.extend([
    f'<text x="70" y="55" font-family="Arial, Noto Sans JP, sans-serif" font-size="36" font-weight="700" fill="#263238">{"1階駐車場・車両動線" if GROUND_PREVIEW else "2階建てプレイ駐車場"}</text>',
    f'<text x="72" y="84" font-family="Arial, Noto Sans JP, sans-serif" font-size="19" fill="#627078">{"2階床を非表示 / 駐車枠16台 + 後付け支柱14本" if GROUND_PREVIEW else "1/64スケール監査済み / 再印刷不要の後付け柱"}</text>',
    '<rect x="65" y="790" width="1470" height="170" rx="18" fill="#ffffff" stroke="#c8cfcc" stroke-width="2"/>',
    '<text x="95" y="827" font-family="Arial, Noto Sans JP, sans-serif" font-size="22" font-weight="700" fill="#263238">連続した車両動線</text>',
    '<text x="95" y="865" font-family="Arial, Noto Sans JP, sans-serif" font-size="22" fill="#3c4b52">入口 47 mm  →  中央車路 94 mm  →  東側循環路 91 mm</text>',
    '<text x="95" y="900" font-family="Arial, Noto Sans JP, sans-serif" font-size="22" fill="#3c4b52">→  後方スロープ 55 mm  →  西側循環路 91 mm  →  2階車路</text>',
    f'<text x="95" y="936" font-family="Arial, Noto Sans JP, sans-serif" font-size="18" fill="#69777d">{"実効幅：中央車路 86 mm ・ 側方車路 82.5 mm ・ 入口/出口 44 mm" if GROUND_PREVIEW else "既存柱8本 + 後付け柱14本 ・ 各階16台 ・ 基準車両 72 × 32 mm"}</text>',
    '</svg>',
])

OUTPUT.write_text("\n".join(svg), encoding="utf-8")
print(OUTPUT)
