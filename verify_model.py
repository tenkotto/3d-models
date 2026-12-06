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


def verify():
    names = ['parking_6', 'base', 'markings', 'wheel_stops']
    report = {name: inspect_stl(ROOT/'output'/f'{name}.stl') for name in names}
    assert report['parking_6']['size_mm'] == [216,128,6]
    assert report['parking_6']['connected_shells'] == 1
    assert report['base']['connected_shells'] == 1
    assert report['markings']['connected_shells'] == 1
    assert report['wheel_stops']['connected_shells'] == 6
    assert math.isclose(report['parking_6']['volume_mm3'],
                        sum(report[n]['volume_mm3'] for n in names[1:]), abs_tol=.05)
    ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    with zipfile.ZipFile(ROOT/'output/parking_6.3mf') as z:
        assert z.testzip() is None
        model = ET.fromstring(z.read('3D/3dmodel.model'))
    assert model.get('unit') == 'millimeter'
    triangles = model.findall('.//m:triangle', ns)
    assert len(triangles) == report['parking_6']['triangles']
    colors = {x.get('displaycolor') for x in model.findall('.//m:base', ns)}
    assert {'#343C46FF','#F5F3E9FF','#F0BC43FF'} <= colors
    report['3mf'] = dict(valid_zip=True, unit='millimeter', triangles=len(triangles), colors=sorted(colors))
    report['scope'] = 'CAD mesh checks only. Physical car fit, slicer settings and printing have not been verified.'
    (ROOT/'output/validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    verify()
