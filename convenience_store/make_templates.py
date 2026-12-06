"""Create exact-size, editable SVG glazing and decal sheets (no photo assets)."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'output'


def sheet(title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><rect width="210" height="297" fill="white"/><g font-family="Arial, sans-serif" fill="#243c3d"><text x="12" y="14" font-size="5">{title}</text><text x="12" y="21" font-size="3">A4 / Print at 100% / Disable fit-to-page</text>']


def label(parts,x,y,t): parts.append(f'<text x="{x}" y="{y}" font-size="3">{t}</text>')


def finish(parts,name):
    parts.append('<path d="M12 279v3h50v-3 M12 282v3 M62 282v3" stroke="#263d3c" fill="none" stroke-width=".25"/><text x="12" y="290" font-size="3">This calibration line must measure exactly 50 mm.</text></g></svg>')
    (ROOT/name).write_text('\n'.join(parts))


parts=sheet('CLEAR GLAZING / CUTTING TEMPLATES')
for x,y,w,h,title in [(12,38,114.6,41.2,'Front left: 114.6 x 41.2 mm'),(12,98,141.4,41.2,'Front right: 141.4 x 41.2 mm'),(12,158,25.6,41.2,'Corner return: 25.6 x 41.2 mm')]:
    label(parts,x,y-4,title)
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#555" stroke-width=".15"/>')
label(parts,12,216,'Cut on the rectangle centerline. Suggested clear film: 0.2-0.5 mm.')
label(parts,12,223,'Attach behind the window frames. Dry-fit before gluing.')
label(parts,12,230,'Door leaves are fixed; glazing is decorative, not functional.')
finish(parts,'glazing_templates_A4.svg')

parts=sheet('STOREFRONT DECALS / 1:64')
for y,title in [(35,'Left fascia: 144 x 14 mm'),(61,'Right fascia: 144 x 14 mm')]:
    label(parts,12,y-4,title)
    parts.append(f'<g transform="translate(12 {y})"><rect width="144" height="14" fill="#f9f7ed" stroke="#bbb" stroke-width=".1"/><rect y="1.5" width="144" height="1.5" fill="#ed7727"/><rect y="4.8" width="144" height="3.2" fill="#087750"/><rect y="10.4" width="144" height="1.6" fill="#ce2635"/></g>')
label(parts,12,89,'Corner fascia: 30 x 14 mm')
parts.append('<g transform="translate(12 93)"><rect width="30" height="14" fill="#f9f7ed" stroke="#bbb" stroke-width=".1"/><rect y="1.5" width="30" height="1.5" fill="#ed7727"/><rect y="4.8" width="30" height="3.2" fill="#087750"/><rect y="10.4" width="30" height="1.6" fill="#ce2635"/></g>')
label(parts,12,120,'Logo plates: 15 x 15 mm (two copies, hand-drawn interpretation)')
for x in [12,35]:
    parts.append(f'<g transform="translate({x} 125) scale({15/17})"><rect width="17" height="17" fill="#faf8ef"/><path d="M2.7 2.3H14.4L11.4 5.8H2.7Z" fill="#ed7727"/><path d="M11.4 5.8L14.4 2.3L10.4 13.9H6.9Z" fill="#d92d30"/><text x="8.5" y="13.25" text-anchor="middle" font-size="2.89" font-weight="bold" fill="#087750">ELEVEN</text></g>')
for y,w,title in [(159,114.6,'Window safety strip, left'),(175,141.4,'Window safety strip, right')]:
    label(parts,12,y-4,title)
    parts.append(f'<rect x="12" y="{y}" width="{w}" height="1.4" fill="#f4f4e8" stroke="#ccc" stroke-width=".06"/>')
    for x in range(16,int(w+10),10):
        parts.append(f'<rect x="{x}" y="{y+.1}" width="1.3" height=".25" fill="#ed7727"/><rect x="{x}" y="{y+.6}" width="1.3" height=".3" fill="#087750"/>')
label(parts,12,195,'Window service placard: 16 x 5 mm')
parts.append('<rect x="12" y="199" width="16" height="5" fill="#f9f5e8"/><text x="13" y="202.7" font-size="2.6" font-family="Hiragino Sans, sans-serif" fill="#c62936">たばこ<tspan fill="#087750"> 酒</tspan></text>')
label(parts,12,222,'Use thin sticker paper or waterslide decal paper.')
label(parts,12,229,'Trim fascia decals around the raised logo and the building corner.')
label(parts,12,236,'Model markings are simplified from the reference photograph.')
finish(parts,'decals_A4.svg')
print('SVG cutting and decal sheets created.')
