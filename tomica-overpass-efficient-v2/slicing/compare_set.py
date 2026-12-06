"""Slice every required type under the same assumptions; no printer is contacted."""
from pathlib import Path
import json, hashlib
from benchmark import run,ROOT
BASE=ROOT.parent/'parts'
RAMPS=['ramp_1','ramp_2','ramp_3','ramp_4','ramp_5_abutment']
def row(name,density):
    support=name=='ramp_1'
    label=f'{name}_{density}'+('_support' if support else '')
    assert run(BASE/(name+'.stl'),density,label,support)==0
    folder=ROOT/'runs'/label
    d=json.loads((folder/'result.json').read_text());assert d['return_code']==0
    plates=d['sliced_plates'];assert len(plates)==1
    p=plates[0];assert not p['warning_message'],p['warning_message']
    b=p['objects'][0]['bbox'];assert b['x']>=5 and b['y']>=5 and b['x']+b['width']<=251 and b['y']+b['depth']<=251
    config=json.loads((folder/'resolved_settings.json').read_text())
    assert config['sparse_infill_density']==f'{density}%' and config['wall_loops']=='3' and config['enable_support']==str(int(support)) and config['curr_bed_type']=='Textured PEI Plate'
    return dict(part=name,quantity=2 if name in RAMPS else 1,infill_percent=density,support=support,grams=sum(f['total_used_g'] for f in p['filaments']),seconds=p['total_predication'],bbox=b,warning=p['warning_message'],source_sha256=hashlib.sha256((BASE/(name+'.stl')).read_bytes()).hexdigest(),gcode_sha256=hashlib.sha256((folder/'plate_1.gcode').read_bytes()).hexdigest())
def main():
    baseline=[row(n,10) for n in RAMPS]
    efficient=[baseline[0]]+[row(n,5) for n in RAMPS[1:]]
    deck=row('bridge_deck',15)
    baseline.append(deck);efficient.append(deck)
    def totals(rows):return dict(grams=sum(r['grams']*r['quantity'] for r in rows),hours=sum(r['seconds']*r['quantity'] for r in rows)/3600)
    b=totals(baseline);e=totals(efficient)
    report=dict(printer_assumption='Bambu Lab A1, 0.4 mm nozzle, textured PEI, Generic PLA 1.24 g/cm3',slicer='Bambu Studio 02.09.01.70',layer_height_mm=.2,walls=3,top_layers=5,bottom_layers=3,infill='gyroid',supports='ramp_1 only, normal auto / snug / on bed only',brim=False,colour='single colour; paint markings',baseline=baseline,efficient=efficient,baseline_total=b,efficient_total=e,saved_grams=b['grams']-e['grams'],saved_percent=100*(1-e['grams']/b['grams']),excluded='Optional coupons, existing lower roads, failed prints, purge/calibration outside slicer estimates; no physical verification')
    (ROOT/'material_comparison.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ['baseline','efficient']},indent=2))
if __name__=='__main__':main()
