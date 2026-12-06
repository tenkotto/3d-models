"""Local material comparison only; printer is an assumption, not the user's printer."""
from pathlib import Path
import json, subprocess, sys, re, zipfile
ROOT=Path(__file__).resolve().parent
PROFILES=Path('/Applications/BambuStudio.app/Contents/Resources/profiles/BBL')
BIN='/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'
def resolve(category,name):
    d=json.loads((PROFILES/category/(name+'.json')).read_text())
    result=resolve(category,d['inherits']) if d.get('inherits') else {}
    for inc in d.get('include',[]): result.update(resolve(category,inc))
    result.update(d)
    result.pop('inherits',None);result.pop('include',None)
    return result
def settings(density,support=False):
    folder=ROOT/'profiles';folder.mkdir(exist_ok=True)
    m=resolve('machine','Bambu Lab A1 0.4 nozzle')
    f=resolve('filament','Generic PLA @BBL A1')
    p=resolve('process','0.20mm Standard @BBL A1')
    p.update(wall_loops='3',top_shell_layers='5',top_shell_thickness='1',bottom_shell_layers='3',sparse_infill_density=f'{density}%',sparse_infill_pattern='gyroid',enable_support='0',brim_type='no_brim',curr_bed_type='Textured PEI Plate')
    if support:p.update(enable_support='1',support_type='normal(auto)',support_style='snug',support_on_build_plate_only='1')
    paths=[]
    for name,d in [('machine',m),('filament',f),(f'process_{density}'+('_support' if support else ''),p)]:
        dest=folder/(name+'.json');dest.write_text(json.dumps(d,indent=2));paths.append(dest)
    return paths
def run(stl,density,label,support=False):
    machine,filament,process=settings(density,support)
    out=ROOT/'runs'/label;out.mkdir(parents=True,exist_ok=True)
    command=[BIN,'--datadir',str(out/'datadir'),'--debug','2','--load-settings',f'{machine};{process}','--load-filaments',str(filament),'--arrange','1','--orient','0','--ensure-on-bed','--slice','0','--outputdir',str(out),'--export-settings',str(out/'resolved_settings.json'),str(stl.resolve())]
    (out/'command.json').write_text(json.dumps(command,indent=2))
    with (out/'slice.log').open('w') as log:
        result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
    print(label,'exit',result.returncode,flush=True)
    if result.returncode: print((out/'slice.log').read_text()[-7000:]);return result.returncode
    text=(out/'plate_1.gcode').read_text()
    lines=[s for s in text.splitlines() if any(k in s.lower() for k in ['filament used','total filament','estimated printing time','total estimated time'])]
    (out/'material_summary.txt').write_text('\n'.join(lines));print('\n'.join(lines),flush=True)
    return 0
if __name__=='__main__':sys.exit(run(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3],'--support' in sys.argv))
