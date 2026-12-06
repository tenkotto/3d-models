"""Check exported binary STL topology and 3MF geometry, using only Python stdlib."""
from collections import defaultdict
from pathlib import Path
import json
import math
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent


def inspect_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    assert len(data) == 84 + 50 * count, f'{path.name}: invalid binary STL'
    vertices, ids, faces = [], {}, []
    for i in range(count):
        raw = struct.unpack_from('<12fH', data, 84 + 50 * i)
        face = []
        for j in range(3):
            v = tuple(round(x, 5) for x in raw[3 + 3*j:6 + 3*j])
            if v not in ids:
                ids[v] = len(vertices)
                vertices.append(v)
            face.append(ids[v])
        assert len(set(face)) == 3, f'{path.name}: degenerate face'
        faces.append(face)
    edges, graph = defaultdict(list), defaultdict(set)
    volume = 0
    for a, b, c in faces:
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        cross = (vb[1]*vc[2]-vb[2]*vc[1], vb[2]*vc[0]-vb[0]*vc[2], vb[0]*vc[1]-vb[1]*vc[0])
        volume += sum(va[j]*cross[j] for j in range(3))/6
        for u, v in [(a,b),(b,c),(c,a)]:
            edges[tuple(sorted((u,v)))].append((u,v))
            graph[u].add(v)
            graph[v].add(u)
    assert all(len(e) == 2 for e in edges.values()), f'{path.name}: open/nonmanifold edge'
    assert all(e[0] == e[1][::-1] for e in edges.values()), f'{path.name}: inconsistent winding'
    assert volume > 0, f'{path.name}: nonpositive volume'
    unseen, shells = set(range(len(vertices))), 0
    while unseen:
        shells += 1
        pending = [unseen.pop()]
        while pending:
            for neighbor in graph[pending.pop()]:
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    pending.append(neighbor)
    lo = [min(v[j] for v in vertices) for j in range(3)]
    hi = [max(v[j] for v in vertices) for j in range(3)]
    return dict(triangles=count, closed=True, consistent_winding=True,
                connected_shells=shells, min_mm=lo, max_mm=hi,
                size_mm=[round(hi[j]-lo[j], 5) for j in range(3)],
                volume_mm3=round(volume, 4))

