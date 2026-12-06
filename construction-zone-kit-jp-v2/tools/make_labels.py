"""Create 100%-size SVG decals with outlined Japanese lettering; no installed font needed to print."""
from pathlib import Path
import subprocess, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
cmd=['/usr/bin/arch','-x86_64','/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD']
paths={}
for layer in ['work_red','work_black','closed_red','barrier_text']:
 path=ROOT/'output'/(layer+'_outline.svg')
 r=subprocess.run(cmd+['--hardwarnings','-D',f'layer="{layer}"','-o',str(path),str(ROOT/'labels.scad')],capture_output=True,text=True)
 assert r.returncode==0,r.stderr
 doc=ET.parse(path)
 paths[layer]=''.join('<path d="'+p.get('d')+'"/>' for p in doc.findall('.//{http://www.w3.org/2000/svg}path'))
 assert paths[layer]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="80mm" viewBox="0 0 100 80">',
 '<rect width="100" height="80" fill="white"/>',
 '<text x="4" y="6" font-family="sans-serif" font-size="2.5">JP v2 decals / Print at 100% / Cut on panel edge</text>']
for i,kind in enumerate(['work','closed','work','closed']):
 x=4+i*13
 svg.append(f'<g transform="translate({x},34)"><rect x=".6" y="-24.4" width="9" height="20.8" fill="'+('#f6dc30' if kind=='work' else 'white')+'" stroke="#aaa" stroke-width=".05"/>')
 svg.append('<g fill="#d12726">'+paths[kind+'_red']+'</g>')
 if kind=='work':svg.append('<g fill="#202626">'+paths['work_black']+'</g>')
 svg.append('</g>')
for i in range(4):
 x=5+(i%2)*22;y=41+(i//2)*8
 svg.append(f'<g transform="translate({x},{y})"><rect width="17" height="3.7" fill="#f6c930"/>')
 for k in range(5):
  # Keep diagonal bands inside the label bounds using a local clip.
  svg.append(f'<defs><clipPath id="b{i}_{k}"><rect width="17" height="3.7"/></clipPath></defs><path d="M {k*4-3},3.7 l 1.6,0 3.7,-3.7 -1.6,0 Z" fill="#292e2f" clip-path="url(#b{i}_{k})"/>')
 svg.append('<g transform="translate(8.5,1.85)" fill="white">'+paths['barrier_text']+'</g></g>')
for i,num in enumerate(['30','00']):
 svg.append(f'<g transform="translate({58+i*10},12)"><rect width="6.4" height="2" fill="#242628"/><text x="3.2" y="1.65" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="1.9" fill="#ef9b2c">{num}</text></g>')
svg+=['<path d="M 5,64 v 2 m 0,-1 h 20 m 0,-1 v 2" stroke="black" fill="none" stroke-width=".2"/>',
 '<text x="5" y="70" font-family="sans-serif" font-size="2.5">20 mm check: disable Fit to page.</text>',
 '<text x="5" y="75" font-family="sans-serif" font-size="2.3">Use sign_blank.stl for sign decals. Painting is optional.</text>','</svg>']
(ROOT/'output'/'decals_100percent.svg').write_text('\n'.join(svg))
print('Outlined decals_100percent.svg created')
