"""Re-export the model using OpenSCAD, then check the default dimensions."""
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
executable = shutil.which('openscad')
if not executable:
    candidate = Path('/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
    if candidate.exists():
        executable = str(candidate)
if not executable:
    raise SystemExit('Install OpenSCAD and add it to PATH.')
command = [executable]
check = subprocess.run(command+['--version'],capture_output=True,text=True)
if check.returncode and platform.system() == 'Darwin' and 'neon' in check.stderr:
    command = ['/usr/bin/arch','-x86_64',executable]
    subprocess.run(command+['--version'],check=True)
elif check.returncode:
    raise SystemExit(check.stderr)
(ROOT/'output').mkdir(exist_ok=True)
for part, filename in [('all','parking_6'),('base','base'),('markings','markings'),('stops','wheel_stops')]:
    subprocess.run(command+['--hardwarnings','--export-format','binstl','-D',f'part="{part}"',
                   '-o',str(ROOT/'output'/f'{filename}.stl'),str(ROOT/'parking_6.scad')],check=True)
subprocess.run(command+['--hardwarnings','-o',str(ROOT/'output/parking_6.3mf'),str(ROOT/'parking_6.scad')],check=True)
subprocess.run([sys.executable,str(ROOT/'verify_model.py')],check=True)
if '--preview' in sys.argv:
    subprocess.run([sys.executable,str(ROOT/'render_preview.py')],check=True)
