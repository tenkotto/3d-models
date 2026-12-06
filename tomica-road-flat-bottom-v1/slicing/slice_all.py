"""Check every delivered type with support disabled; no printer connection."""
from pathlib import Path
import json,hashlib
from benchmark import run,ROOT
def main():
 rows={}
 for path in sorted((ROOT.parent/'parts').glob('*/*.stl')):
  group=path.parent.name;name=path.stem
  density=5 if group=='overpass' and name in ['ramp_2','ramp_3','ramp_4','ramp_5_abutment'] else 15 if name=='bridge_deck' else 10
  label=f'{group}_{name}'
  assert run(path,density,label,support=False)==0
  folder=ROOT/'runs'/label;result=json.loads((folder/'result.json').read_text());config=json.loads((folder/'resolved_settings.json').read_text())
  assert result['return_code']==0 and len(result['sliced_plates'])==1
  p=result['sliced_plates'][0];assert not p['warning_message'],(label,p['warning_message'])
  assert config['enable_support']=='0';assert not any(k.startswith('Support') and v>0 for k,v in p['feature_type_times'].items())
  box=p['objects'][0]['bbox'];assert box['x']>=5 and box['y']>=5 and box['x']+box['width']<=251 and box['y']+box['depth']<=251
  rows[f'{group}/{name}']=dict(infill_percent=density,support=False,warning=p['warning_message'],grams=sum(f['total_used_g'] for f in p['filaments']),hours=p['total_predication']/3600,placement=box,stl_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gcode_sha256=hashlib.sha256((folder/'plate_1.gcode').read_bytes()).hexdigest())
 report=dict(assumptions='Bambu Studio 02.09.01.70; A1; 0.4 mm nozzle; PLA; textured PEI; 0.2 mm layers; 3 walls; 5 top / 3 bottom layers; gyroid; supports off; brim off. User printer not confirmed.',parts=rows)
 (ROOT/'results.json').write_text(json.dumps(report,indent=2));print('ALL 17 TYPES: no support paths, no per-plate warnings',flush=True)
if __name__=='__main__':main()
