"""Create a verified release without machine-specific G-code or caches."""
from pathlib import Path
import json,zipfile,hashlib
ROOT=Path(__file__).resolve().parent
def main():
 report=json.loads((ROOT/'output'/'validation.json').read_text());rows=report['slicer']['parts']
 lines=['FLAT-BOTTOM TOMICA ROADS / 平底版の印刷設定','',
 'Print files are in parts/. Choose STL OR 3MF, not both.',
 'All 17 main types were sliced with SUPPORTS OFF. Geometry-only 3MFs do not apply printer settings automatically.',
 '印刷するのは parts/ 内だけです。必要な道路だけ選び、サポートをOFFにしてください。',
 '', 'Assumed profile: Bambu A1 / 0.4 mm / PLA / textured PEI / 0.2 mm layers',
 '3 walls / 5 top layers (minimum 1 mm) / 3 bottom layers / gyroid / no brim',
 'Keep the supplied orientation, Z=0, at 100% scale. Check your printer bed.',
 'Physical printing, fit and strength have NOT been verified.',
 '', 'File path relative to parts/ | Quantity | Infill | Size mm | Estimated grams each | Hours each']
 for key,row in rows.items():
  group,name=key.split('/');quantity=('1' if name=='bridge_deck' else '2') if group=='overpass' else 'as needed'
  size=' x '.join(f'{v:g}' for v in report['parts'][key]['size_mm'])
  lines.append(f"{key}.3mf | {quantity} | {row['infill_percent']}% | {size} | {row['grams']:.2f} g | {row['hours']:.2f} h")
 overpass_g=sum(row['grams']*(1 if key.endswith('bridge_deck') else 2) for key,row in rows.items() if key.startswith('overpass/'))
 lines+=['',f'Complete overpass: 11 pieces, estimated {overpass_g:.2f} g.',
 'Order: 1 - 2 - 3 - 4 - 5 - BRIDGE - 5 - 4 - 3 - 2 - 1.',
 'Rotate the opposite approach 180 degrees on the table; do not flip it over.',
 'Bridge locating pockets remain. Seat the deck on all four pads after positioning the lower road.',
 '', '立体交差の ramp_2〜5 と bridge_deck は旧版と同じです。印刷済みなら再利用できます。',
 '旧版の道路もそのまま接続できます。今後の印刷に、この平底版を使用してください。',
 '最初は直線1枚と ramp_1 を試し、接続・反り・第一層を確認してください。',
 'v5/curve and terrain/hill_curve are historical 90-degree options; use flow/ for gentle bends.',
 'output/, reference/ and reference_components/ are NOT print parts.',
 'See README.md for assembly and validation limits.']
 (ROOT/'PRINT_SETTINGS.txt').write_text('\n'.join(lines)+'\n')
 files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'datadir' not in p.parts and p.suffix not in ['.zip','.gcode'] and p.name!='manifest.json')
 manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2));files.append(ROOT/'manifest.json')
 target=ROOT/(ROOT.name+'.zip')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  for p in files:z.write(p,Path(ROOT.name)/p.relative_to(ROOT))
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  for name,digest in manifest.items():assert hashlib.sha256(z.read(ROOT.name+'/'+name)).hexdigest()==digest
  assert not any(name.endswith('.gcode') for name in z.namelist())
 print(target);print('ZIP integrity and SHA-256 manifest passed;',len(rows),'main types, STL + 3MF.')
if __name__=='__main__':main()
