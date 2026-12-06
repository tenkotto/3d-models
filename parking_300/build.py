"""Export and verify the 300 mm parking lot. Requires OpenSCAD; preview needs NumPy/Pillow."""
from pathlib import Path
import json
import math
import platform
import shutil
import struct
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
from mesh_check import inspect_stl


def main():
    exe = shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'
    cmd = [exe]
    probe = subprocess.run(cmd + ['--version'], capture_output=True, text=True)
    if probe.returncode and platform.system() == 'Darwin' and 'neon' in probe.stderr.lower():
        cmd = ['/usr/bin/arch', '-x86_64', exe]
    for directory in ['parts', 'output']:
        (ROOT / directory).mkdir(exist_ok=True)
    paths = {'all': 'output/parking_300', 'left': 'parts/parking_left',
             'right': 'parts/parking_right', 'base': 'output/base',
             'markings': 'output/markings', 'stops': 'output/wheel_stops',
             'joiner': 'parts/parking_joiner'}
    report = {}
    for part, path in paths.items():
        for extension in (['stl', '3mf'] if part in ['all', 'left', 'right'] else ['stl']):
            destination = ROOT / f'{path}.{extension}'
            flags = ['--export-format', 'binstl'] if extension == 'stl' else []
            result = subprocess.run(cmd + ['--hardwarnings'] + flags +
                ['-D', f'part="{part}"', '-o', str(destination), str(ROOT / 'parking_300.scad')],
                capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        report[part] = inspect_stl(ROOT / f'{path}.stl')
        # The whole/base exports contain two enclosed connector-pocket surfaces;
        # printable halves expose those pockets at the seam and remain one shell.
        expected_shells = 6 if part == 'stops' else 3 if part in ('all','base') else 1
        assert report[part]['connected_shells'] == expected_shells
        print(part, report[part]['size_mm'], 'closed', flush=True)
    assert report['all']['size_mm'] == [300, 128, 6]
    for part in ['left', 'right']:
        assert report[part]['min_mm'] == [0, 0, 0]
        assert report[part]['size_mm'] == [150, 128, 6]
    assert report['joiner']['size_mm'] == [12, 6, 1]
    total = report['all']['volume_mm3']
    for parts in [('left', 'right'), ('base', 'markings', 'stops')]:
        assert math.isclose(total, sum(report[p]['volume_mm3'] for p in parts), abs_tol=.05)
    def stl_vertices(path):
        data = path.read_bytes()
        count = struct.unpack_from('<I', data, 80)[0]
        return [struct.unpack_from('<3f', data, 84 + i*50 + 12 + j*12)
                for i in range(count) for j in range(3)]

    # Verify the six exported stops occupy the six intended centers.
    vertices = stl_vertices(ROOT / 'output/wheel_stops.stl')
    centers = [45 + 42*i for i in range(6)]
    bounds = []
    for center in centers:
        group = [p for p in vertices if center-11.01 <= p[0] <= center+11.01]
        lo = [min(p[k] for p in group) for k in range(3)]
        hi = [max(p[k] for p in group) for k in range(3)]
        assert lo == [center-11, 111, 3] and hi == [center+11, 115, 6]
        bounds.append([lo, hi])
    assert all(any(abs(p[0]-c) <= 11.01 for c in centers) for p in vertices)
    # Verify the entrance is a printable low nose followed by a smooth ramp.
    base_vertices = stl_vertices(ROOT / 'output/base.stl')
    nose_top = max(p[2] for p in base_vertices if abs(p[1]) < .001)
    ramp_end_top = max(p[2] for p in base_vertices if abs(p[1]-18) < .02)
    assert math.isclose(nose_top, .2, abs_tol=.001)
    assert math.isclose(ramp_end_top, 3, abs_tol=.001)
    ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    for part in ['all', 'left', 'right']:
        with zipfile.ZipFile(ROOT / f'{paths[part]}.3mf') as z:
            assert z.testzip() is None
            model = ET.fromstring(z.read('3D/3dmodel.model'))
        assert model.get('unit') == 'millimeter'
        vs = [[float(v.get(k)) for k in ('x','y','z')]
              for v in model.findall('.//m:vertex', ns)]
        size = [round(max(v[k] for v in vs)-min(v[k] for v in vs), 5) for k in range(3)]
        assert size == report[part]['size_mm']
    report['layout'] = {'bay_count': 6, 'pitch_mm': 42, 'clear_width_mm': 40.8,
                        'depth_mm': 78, 'stop_centers_x_mm': centers,
                        'stop_bounds_mm': bounds, 'store_slab_width_mm': 300,
                        'parking_row_width_mm': 252, 'side_zone_mm': 24,
                        'full_scale_bay_width_m': 2.688,
                        'access_ramp_depth_mm': 18,
                        'access_nose_thickness_mm': nose_top,
                        'access_ramp_slope_deg': round(math.degrees(math.atan2(3-.2, 18)), 2),
                        'assembled_right_half_offset_mm': [150, 0, 0],
                        'joiner_copies': 2, 'joiner_size_mm': [12,6,1],
                        'joiner_slot_clearance_mm': .2, 'joiner_centers_y_mm': [30,90]}
    report['scope'] = 'CAD meshes and dimensions verified. Slicing, printing, car fit and glue joints untested.'
    if '--preview' in sys.argv:
        import render_mesh as render
        import numpy as np
        render.ROOT = ROOT
        parking = render.load(ROOT / 'output/parking_300.3mf')
        render.render([parking], 'parking_preview.png', 'SIX BAYS / FLUSH ACCESS RAMP',
                      '300 mm width / 42 mm bay pitch / 18 mm smooth entrance ramp',
                      'Print two halves: 150 x 128 x 6 mm each | Actual CAD mesh', yaw=8, elevation=57)
        halves = [render.load(ROOT / 'parts/parking_left.3mf'),
                  render.load(ROOT / 'parts/parking_right.3mf', (165, 0, 0))]
        render.render(halves, 'split_preview.png', 'TWO PRINTABLE HALVES',
                      'Print one left half and one right half; join along the center divider',
                      'Each part: 150 x 128 x 6 mm | 100% scale, millimeters | Flat base on bed',
                      yaw=8, elevation=60)
        # The store is unchanged; this optional scene uses its existing assembly export.
        store_path = ROOT.parent / 'convenience_store/output/store_assembled.3mf'
        if store_path.exists():
            store = render.load(store_path, (0, 128, 0))
            assert round(np.ptp(store[0][:,0]), 5) == 300
            all_vertices = np.vstack([store[0], parking[0]])
            assert np.allclose(np.ptp(all_vertices, axis=0), [300,330,67])
            report['combined_footprint_mm'] = [300,330,67]
            render.render([store, parking], 'store_with_parking.png', 'STORE + SIX-SPACE PARKING / 1:64',
                          '300 mm aligned width / 42 mm bay pitch / low-floor access ramp',
                          'Combined footprint: 300 x 330 mm | Actual CAD geometry | Photo-based store dimensions',
                          yaw=22, elevation=36)
            render.write_scene([store, parking])
    (ROOT / 'output/validation.json').write_text(json.dumps(report, indent=2)+'\n')
    with zipfile.ZipFile(ROOT / 'output/parking_300_print_kit.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(ROOT.rglob('*')):
            if (
                path.is_file()
                and path.suffix != '.zip'
                and '__pycache__' not in path.parts
                and not any(part.startswith('.') for part in path.relative_to(ROOT).parts)
            ):
                z.write(path, 'parking_300/' + str(path.relative_to(ROOT)))
    print('Validated and packaged.', flush=True)


if __name__ == '__main__':
    main()
