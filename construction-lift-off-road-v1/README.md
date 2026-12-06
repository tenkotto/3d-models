# Lift-off road plate / 鉄板を外す道路工事ギミック

Canonical folder: `./construction-lift-off-road-v1`

**Ready for a test print, not physically verified.** This is an independent add-on. Existing JP v2 parts and v5 roads are unchanged.

鉄板を持ち上げると、浅い工事穴と青い水道管が見える道路です。戻すと車を通せる遊びを想定しています。青い管と継手は道路本体に一体化しており、取り外せる小石・ピン・磁石はありません。色は塗装例で、単色でも印刷できます。

## Print files / 印刷対象

| File | Qty | Print bounds, mm | Use |
|---|---:|---|---|
| `parts/road_base.stl` | 1 | 160 × 112 × 6.7 | New road with integral pipe and markings |
| `parts/road_plate_reuse.stl` | 1, only if needed | 47.625 × 23.8125 × 1 | Unchanged copy of JP v2 `road_plate.stl` |
| `optional/fit_coupon.stl` | Optional 1 | 32 × 62 × 6.4 | Small plate-seat test before printing the road |

**JP v2の鉄板を印刷済みなら、鉄板は再印刷不要です。** 新規の本番部品は道路本体1点です。元の鉄板STLと同じSHA-256であることを確認しました。旧v1の50 × 36 mm鉄板とは寸法が異なり、互換ではありません。

- `plates/00_fit_trial.3mf`: fit coupon and one plate; remove the plate object in your slicer if reusing an existing print.
- `plates/01_road_base.3mf`: the new road only.
- `plates/02_plate_only_if_needed.3mf`: spare plate only.
- `output/*_VIEW_ONLY.3mf`: assembled open/closed scenes, **not print layouts**.
- `output/open_preview.png`, `closed_preview.png`, `fit_detail.png`: actual exported-mesh previews. Colour is a painting guide, not filament assignment.

All print 3MF files are geometry-only, millimetres, at 100% scale. They contain no printer profile, supports, G-code or multicolour settings. Assumed bed: 180 × 180 mm, at least 5 mm edge clearance before skirt/brim.

## How to use / 組立と遊び方

1. Print the fit coupon first. Test the plate's drop-in fit and easy removal. Do not force it into the pocket; check elephant foot and paint thickness if it binds.
2. Print the road with its flat bottom on the bed. Paint the roadway dark grey, markings white, excavation earth-brown and fixed pipe blue if desired. Keep the seat and plate edges thinly painted or unpainted.
3. Place the road on a flat, firm surface. Rotate the plate so its **long side runs across one lane**; the two lifting holes are near the road edge and centre line. Lower it onto the recessed ledges. Its maximum top surface is nominally flush with the 6.4 mm deck.
4. Lift vertically using the two edge scoops. Grip the exposed plate edges; the small lifting holes are decorative and do not need a tool. Put the removed plate beside the road, not in the open lane.
5. Use your existing cones/signs to close the excavated lane. Let cars use the other lane until the plate is replaced. No sign/cone reprint is needed.

鉄板は接着しないでください。手でそっと置く方式で、ロックやスナップはありません。指を穴へ押し込まず、くぼみから鉄板の縁をつまんで持ち上げます。14 mmのくぼみは指を通す穴ではなく、縁をつまむための逃げです。

## Compatibility / 接続と寸法

This is a **standalone floor-use section**, not a replacement v5 road tile. Its 112 mm width matches the existing road kit's width, but it has no dovetails and its approach lips are 0.4 mm high, not the v5 road's 2.4 mm deck. Do not claim a flush mechanical join by butting the two together. No original road needs cutting or reprinting.

- Flat work deck: Z6.4 mm; painted markings add 0.3 mm.
- Two eased approaches: 64 mm run each, 6 mm rise from a 0.4 mm lip. Maximum analytic grade 14.0625% (about 8.0°); average grade 9.375%.
- Plate seat: Z5.4 mm, 0.3 mm clearance per side. The nominal 1 mm plate rests on continuous side ledges, interrupted locally by the two scoops. Four non-collinear support positions were checked against the actual mesh.
- Central trench opening: 19 × 42 mm, rounded corners; floor Z2 mm, 4.4 mm below the road surface. This is deliberately shallow cutaway scenery, not a literal burial-depth model.
- Pipe: outside diameter 2.8125 mm, partly buried in the base. Simplified collars reach Z3.8, leaving 1.6 mm below the plate underside.
- Main unsupported plate span: 19 mm along vehicle travel. This is a thin miniature plate, not a hand-load-bearing bridge.
- Narrowest conservative opposing-lane space: about 44.9 mm between the scoop extent and outer edge marking. Assumed car body width 35 mm leaves about 9.9 mm total side clearance; centre that car around Y83.6 or Y84 mm. No turning manoeuvre is required for the straight path.

## Printing / 初回の設定候補

Start with a 0.4 mm nozzle and 0.2 mm layers. For the road, 3 walls and 4 top/bottom layers with roughly 15–20% infill are starting assumptions, not validated settings. Use **solid layers / 100% infill for the 1 mm plate**; weak bridging cannot be compensated by the CAD check. Material choice, temperature, cooling and speeds remain printer-specific.

The source geometry is intended for support-free printing: a flat bottom, upward-open pocket and pipe fused into the floor. Still inspect layer preview for the plate ledges, shallow end lips and pipe collars. A brim may help warping, but must be trimmed away from the plate fit. No actual slicing or printing has been performed. If you use another nozzle, layer height or material, repeat the coupon test.

## Verification / 検証済み・未確認

**CAD and exported meshes:** all three STL files are closed, consistently wound, positive-volume, single-shell, finite and nondegenerate; dimensions and Z=0 contact were checked. Plate clearance is 0.3 mm per side. Six lifted positions (0.001–12 mm) produced empty actual-mesh intersections. The recess has no overhanging catch, so the intended release is straight upward, not sliding or twisting.

**Vehicle-route simulation:** an assumed 70 × 35 mm car, 40 mm wheelbase, 5 mm wheel radius, 2 mm flat-ground body clearance and 15 mm front/rear overhang was sampled over exported triangle profiles. Minimum calculated bumper/body clearance is about **0.39 mm** on the revised ramps, for the covered lane and clear opposing lane. The first, shorter ramp failed this check and was lengthened. This small computed margin is not a guarantee for your toys: longer vehicles, low bumpers, different wheels and print warp may still catch.

**Slicer geometry import:** all three layouts imported into Bambu Studio with each object reported manifold. This is an import/layout check, not a sliced toolpath or material validation.

**実印刷・実車での走行・鉄板のたわみ・強度・着脱のしやすさ・子供が扱う際の安全性は未確認です。** まず試験片と鉄板を確認し、道路を印刷したら手元のトミカをゆっくり往復させてください。浮き、引っ掛かり、割れ、鋭い縁があれば使用を止めて修正してください。

小部品の誤飲や薄い板の破損に注意してください。安全認証済みの玩具ではありません。3歳未満・物を口に入れる子には渡さず、大人の監督下で使ってください。上から手や体重をかけたり、踏んだりしないでください。実物の道路工事・覆工の設計として使用できません。

## Rebuild

Python 3 + NumPy + Pillow, OpenSCAD and Bambu Studio are required by the supplied macOS scripts.

```sh
python3 build.py
python3 package.py
```

`tools/kit_support.py` is the copied internal mesh/3MF utility from JP v2; do not run it as a model builder. The supplied plate STL is the authoritative unchanged reuse part. `model.scad` generates only the new road and fit coupon. `package.py` runs the scale-audit helper, verifies the current source hash and package manifest, and tests the final ZIP. See REFERENCES.md for sources and scale exceptions.
