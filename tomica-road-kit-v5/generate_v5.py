#!/usr/bin/env python3
"""Generate the town-play v5 Tomica road kit from the original v4 meshes.

The script deliberately uses only Python's standard library so the kit can be
regenerated without a CAD installation.  Original geometry and connector
dimensions are preserved.  Road markings are adjusted to a 0.4 mm height and
two optional pedestrian-crossing variants are added.
"""

from __future__ import annotations

import math
import struct
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


SOURCE_DIR = (Path.home() / "Downloads/tomica-road-kit")
OUTPUT_DIR = Path(__file__).resolve().parent


def read_binary_stl(path: Path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + count * 50:
        raise ValueError(f"Unexpected STL size: {path}")
    triangles = []
    for index in range(count):
        values = struct.unpack_from("<12fH", data, 84 + index * 50)
        triangles.append(
            (
                tuple(values[3:6]),
                tuple(values[6:9]),
                tuple(values[9:12]),
            )
        )
    return triangles


def triangle_normal(triangle):
    a, b, c = triangle
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(value * value for value in cross))
    if length == 0:
        return (0.0, 0.0, 0.0)
    return tuple(value / length for value in cross)


def triangle_area(triangle):
    a, b, c = triangle
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    return 0.5 * math.sqrt(sum(value * value for value in cross))


def remap_marking_height(triangles, flatten=False):
    target = 2.4 if flatten else 2.8
    remapped = []
    for triangle in triangles:
        changed = tuple(
            (round(point[0], 5), round(point[1], 5), target)
            if abs(point[2] - 2.9) < 1e-5
            else (
                round(point[0], 5),
                round(point[1], 5),
                2.4 if abs(point[2] - 2.4) < 1e-5 else round(point[2], 5),
            )
            for point in triangle
        )
        if triangle_area(changed) > 1e-5:
            remapped.append(changed)
    return remapped


def make_unmarked_base(triangles):
    """Remove raised paint and rebuild a clean, watertight z=2.4 road cap.

    The original hollow construction divides the complete footprint between
    downward-facing bed-contact faces at z=0 and cavity-ceiling faces at
    z=1.2.  Projecting those two non-overlapping regions to z=2.4 creates a
    clean cap without depending on a mesh Boolean operation.
    """
    result = []
    cap_sources = []
    for triangle in triangles:
        rounded = tuple(
            (
                round(point[0], 5),
                round(point[1], 5),
                2.4 if abs(point[2] - 2.4) < 1e-5 else round(point[2], 5),
            )
            for point in triangle
        )
        zs = [point[2] for point in rounded]
        if max(zs) <= 2.4:
            is_old_top = max(zs) - min(zs) < 1e-5 and abs(zs[0] - 2.4) < 1e-5
            if not is_old_top:
                result.append(rounded)

        if max(zs) - min(zs) < 1e-5 and (abs(zs[0]) < 1e-5 or abs(zs[0] - 1.2) < 1e-5):
            # Only downward-facing surfaces tile the footprint without overlap.
            a, b, c = rounded
            cross_z = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross_z < 0:
                cap_sources.append(rounded)

    for triangle in cap_sources:
        projected = tuple((point[0], point[1], 2.4) for point in reversed(triangle))
        if triangle_area(projected) > 1e-5:
            result.append(projected)
    return result


def make_unmarked_straight(triangles):
    """Flatten the straight markings and resolve two inherited T-junctions."""
    flattened = remap_marking_height(triangles, flatten=True)
    replacements = {
        frozenset(((21.5, 11.0, 2.4), (169.5, 8.0, 2.4), (169.5, 11.0, 2.4))): [
            ((21.5, 11.0, 2.4), (169.5, 8.0, 2.4), (34.42857, 11.0, 2.4)),
            ((34.42857, 11.0, 2.4), (169.5, 8.0, 2.4), (41.36193, 11.0, 2.4)),
            ((41.36193, 11.0, 2.4), (169.5, 8.0, 2.4), (169.5, 11.0, 2.4)),
        ],
        frozenset(((21.5, 101.0, 2.4), (169.5, 101.0, 2.4), (21.5, 104.0, 2.4))): [
            ((21.5, 101.0, 2.4), (149.63808, 101.0, 2.4), (21.5, 104.0, 2.4)),
            ((149.63808, 101.0, 2.4), (156.57143, 101.0, 2.4), (21.5, 104.0, 2.4)),
            ((156.57143, 101.0, 2.4), (169.5, 101.0, 2.4), (21.5, 104.0, 2.4)),
        ],
    }
    result = []
    for triangle in flattened:
        result.extend(replacements.get(frozenset(triangle), [triangle]))
    return result


def box(x0, x1, y0, y1, z0=2.38, z1=2.8):
    """Return an outward-facing closed rectangular marking volume."""
    v = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6),
        (3, 0, 4), (3, 4, 7),
    ]
    return [tuple(v[index] for index in face) for face in faces]


def add_straight_crosswalk_markings(triangles):
    result = list(triangles)

    # Edge lines stop before the crossing, leaving the zebra field uncluttered.
    for y0, y1 in ((8.0, 11.0), (101.0, 104.0)):
        result += box(21.5, 72.0, y0, y1)
        result += box(115.0, 169.5, y0, y1)

    # Centre-line rhythm continues on both approaches.
    for x0, x1 in ((23.5, 47.5), (55.5, 72.0), (115.0, 135.5), (143.5, 167.5)):
        result += box(x0, x1, 54.5, 57.5)

    # Six 3 mm zebra bars: 33 mm overall, about 2.1 m at 1:64 scale.
    for x0 in (77.0, 83.0, 89.0, 95.0, 101.0, 107.0):
        result += box(x0, x0 + 3.0, 6.0, 106.0)

    # Left-hand-traffic stop lines, one on each approach lane.
    result += box(72.0, 75.0, 56.0, 106.0)
    result += box(112.0, 115.0, 6.0, 56.0)
    return result


def add_cross_crosswalk_markings(triangles):
    result = list(triangles)

    # Four zebra crossings sit just outside the central vehicle area.
    bands = ((27.0, 30.0), (33.0, 36.0), (39.0, 42.0), (45.0, 48.0))
    mirrored = tuple((191.0 - high, 191.0 - low) for low, high in bands)
    for x0, x1 in bands + mirrored:
        result += box(x0, x1, 49.0, 142.0)
    for y0, y1 in bands + mirrored:
        result += box(49.0, 142.0, y0, y1)

    # Stop lines are placed before each crossing for Japanese left-hand traffic.
    result += box(23.0, 26.0, 95.5, 142.0)
    result += box(165.0, 168.0, 49.0, 95.5)
    result += box(49.0, 95.5, 23.0, 26.0)
    result += box(95.5, 142.0, 165.0, 168.0)
    return result


def weld_for_3mf(triangles):
    vertices = []
    vertex_ids = {}
    faces = []
    for triangle in triangles:
        face = []
        for point in triangle:
            key = tuple(round(value, 5) for value in point)
            if key not in vertex_ids:
                vertex_ids[key] = len(vertices)
                vertices.append(key)
            face.append(vertex_ids[key])
        if len(set(face)) == 3:
            faces.append(tuple(face))
    return vertices, faces


def write_binary_stl(path: Path, triangles, label: str):
    header = f"Tomica Road Kit v5 - {label}".encode("ascii")[:80].ljust(80, b" ")
    with path.open("wb") as handle:
        handle.write(header)
        handle.write(struct.pack("<I", len(triangles)))
        for triangle in triangles:
            normal = triangle_normal(triangle)
            values = normal + tuple(value for point in triangle for value in point)
            handle.write(struct.pack("<12fH", *values, 0))


def write_3mf(path: Path, triangles, name: str, description: str):
    namespace = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ET.register_namespace("", namespace)
    model = ET.Element(f"{{{namespace}}}model", {"unit": "millimeter"})
    ET.SubElement(model, f"{{{namespace}}}metadata", {"name": "Title"}).text = name
    ET.SubElement(model, f"{{{namespace}}}metadata", {"name": "Description"}).text = description
    resources = ET.SubElement(model, f"{{{namespace}}}resources")
    obj = ET.SubElement(resources, f"{{{namespace}}}object", {"id": "1", "name": name, "type": "model"})
    mesh = ET.SubElement(obj, f"{{{namespace}}}mesh")
    vertex_node = ET.SubElement(mesh, f"{{{namespace}}}vertices")
    triangle_node = ET.SubElement(mesh, f"{{{namespace}}}triangles")
    vertices, faces = weld_for_3mf(triangles)
    for x, y, z in vertices:
        ET.SubElement(vertex_node, f"{{{namespace}}}vertex", {"x": str(x), "y": str(y), "z": str(z)})
    for v1, v2, v3 in faces:
        ET.SubElement(triangle_node, f"{{{namespace}}}triangle", {"v1": str(v1), "v2": str(v2), "v3": str(v3)})
    build = ET.SubElement(model, f"{{{namespace}}}build")
    ET.SubElement(build, f"{{{namespace}}}item", {"objectid": "1"})
    model_xml = ET.tostring(model, encoding="utf-8", xml_declaration=True)

    content_types = b'''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>'''
    relationships = b'''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", relationships)
        archive.writestr("3D/3dmodel.model", model_xml)


def build():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    source = {name: read_binary_stl(SOURCE_DIR / f"{name}.stl") for name in ("straight", "straight_half", "curve", "cross")}
    models = {
        "straight": remap_marking_height(source["straight"]),
        "straight_half": remap_marking_height(source["straight_half"]),
        "curve": remap_marking_height(source["curve"]),
        "cross": remap_marking_height(source["cross"]),
        "straight_crosswalk": add_straight_crosswalk_markings(make_unmarked_straight(source["straight"])),
        "cross_crosswalk": add_cross_crosswalk_markings(remap_marking_height(source["cross"], flatten=True)),
    }
    descriptions = {
        "straight": "160 mm straight road with 0.4 mm raised markings",
        "straight_half": "80 mm straight road with 0.4 mm raised markings",
        "curve": "90-degree R80 centre-line curve with 0.4 mm raised markings",
        "cross": "Four-way intersection with 0.4 mm raised markings",
        "straight_crosswalk": "Straight road with zebra crossing and left-hand-traffic stop lines",
        "cross_crosswalk": "Four-way town intersection with four zebra crossings and stop lines",
    }
    for name, triangles in models.items():
        write_binary_stl(OUTPUT_DIR / f"{name}.stl", triangles, name)
        write_3mf(OUTPUT_DIR / f"{name}.3mf", triangles, name, descriptions[name])
        print(f"{name}: {len(triangles)} triangles")


if __name__ == "__main__":
    build()
