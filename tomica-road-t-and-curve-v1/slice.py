"""Slice the delivered 3MFs using the workspace comparison profile."""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'tomica-road-flat-bottom-v1/slicing'))
import benchmark

results = {}
with tempfile.TemporaryDirectory() as work:
    benchmark.ROOT = Path(work)
    for file in sorted((ROOT/'parts').glob('*.3mf')):
        assert benchmark.run(file, 10, file.stem) == 0
        folder = Path(work)/'runs'/file.stem
        run = json.loads((folder/'result.json').read_text())
        plate, = run['sliced_plates']
        settings = json.loads((folder/'resolved_settings.json').read_text())
        assert run['return_code'] == 0 and not plate['warning_message']
        assert settings['enable_support'] == '0'
        assert not any(k.startswith('Support') and v>0 for k,v in plate['feature_type_times'].items())
        obj, = plate['objects']
        box = obj['bbox']
        assert min(box['x'],box['y']) >= 5 and max(box['x']+box['width'],box['y']+box['depth']) <= 251
        results[file.stem] = dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
            grams=sum(f['total_used_g'] for f in plate['filaments']), minutes=plate['total_predication']/60,
            placed_bbox_mm=box, warning=plate['warning_message'], support_paths=False)
(ROOT/'slicing.json').write_text(json.dumps(dict(profile='Bambu A1, 0.4 mm nozzle, 0.2 mm layers, Generic PLA, 10% gyroid, 3 walls, support/brim off', results=results), indent=2))
