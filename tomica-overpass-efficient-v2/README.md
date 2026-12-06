# Japanese-inspired overpass / フィラメント効率を検証した立体交差 v2

Canonical directory / 保存先:
`./tomica-overpass-efficient-v2`

**Final comparison: approximately 1,649 g and 51.9 hours for all 11 main pieces, versus 1,995 g and 61.7 hours at the baseline settings.** The measured slicer reduction is **345 g / 17.3%**. Both cases use the same geometry, 3 walls, 5 top layers, 3 bottom layers and a 15% deck; approach infill is selected per part. These are estimates from Bambu Studio 02.09.01.70 using an assumed A1 / 0.4 mm / textured PEI / Generic PLA setup, not measurements from the user's printer.

フィラメント効率は、形の体積ではなく実際のスライス結果で比較しました。高い坂の中空化も試しましたが、5%インフィルでは内壁が増えて逆効果だったため不採用です。完成形は v1 と同じ形状で、印刷設定を部品ごとに変更しています。全長約1.79 mの大きなセットなので、省材料設定でも約1.65 kgを使います。**すでに v1 を印刷した部品の再印刷は不要です。**

![Complete actual-mesh assembly](output/overview.png)

A two-lane overpass with eased approach ramps, four bearing pads, locating pegs and a removable deck. The lower road and the ground-level approach connections use the existing v5 road system. **The assembled upper route is approximately 1.79 m long**; gradual ramps and useful under-bridge clearance need substantial space.

Release: **ready for test print / physical fit and strength not verified**. This is for small toy cars on a flat surface, not a load-bearing platform for people.

## Canonical print files / 印刷用ファイル

Print these files in `parts/`. Each `.3mf` has a matching `.stl`; they are alternatives, not additional pieces. Print 11 main pieces total.

| File | Quantity | Actual bounding size, mm | Role |
|---|---:|---:|---|
| `ramp_1.3mf` | 2 | 191 × 112 × 24.95 | Ground entry and eased start |
| `ramp_2.3mf` | 2 | 191 × 112 × 44.84 | Lower approach |
| `ramp_3.3mf` | 2 | 191 × 112 × 69.36 | Middle approach |
| `ramp_4.3mf` | 2 | 191 × 112 × 89.48 | Upper approach |
| `ramp_5_abutment.3mf` | 2 | 191 × 112 × 96.4 | Top approach, abutment and two integrated bearing pads |
| `bridge_deck.3mf` | 1 | 191 × 112 × 22 | Removable deck; installed underside at Z=74.4 |

All parts are saved flat on Z=0 in their print orientations. **Assumed usable bed: 220 × 220 mm**, with at least 5 mm edge allowance. The actual user printer is not confirmed. The supplied parts do not fit a 180 mm-square bed in the supplied orientation. Do not scale them to fit; scale changes would break interfaces and road heights.

Optional adult-only calibration: print `optional/fit_male.3mf` and `optional/fit_female.3mf`, one each, both 40 × 40 × 6 mm. They reproduce one 4 × 6 × 2 mm peg and its 4.6 × 6.6 × 2.3 mm pocket. Keep these separate from children's play parts. Successful coupon fit is not a structural test of the bridge.

Reuse an existing `tomica-road-kit-v5/straight` below the bridge. The preview uses **3 existing straight tiles** to show the crossroad extending out on both sides; the minimum crossing tile is one. Existing ground approach roads are also optional additions. No existing road part needs modification or reprinting.

`reference/straight.stl` is an unchanged build input, not a required extra new print. Files in `output/`, including `*_VIEW_ONLY.3mf`, diagnostic STLs and the full assembly, are **not print plates**. Generic 3MF files contain geometry only: no printer profile, filament assignment or G-code.

## Assembly / 組み立て順序

![Assembly with deck lifted](output/assembly_exploded.png)

1. Test the optional peg/pocket coupons first. Place the female block's recessed face onto the male peg; it should seat without force and lift off. Nominal clearance is 0.3 mm per side and 0.3 mm above the peg.
2. On a level surface, place the lower road. Its centre should cross the upper road's centreline at the middle of the bridge opening. Keep the lower road flat on the table.
3. Build the first approach **1 → 2 → 3 → 4 → 5**, increasing in height. Join the shaped tabs by positioning parts from above. The tops should meet at their matching heights; do not connect sections out of order.
4. Build the other approach with identical printed parts rotated **180° in the tabletop plane**, not flipped upside down or mirrored. From the bridge outward it is **5 → 4 → 3 → 2 → 1**.
5. Position the two abutments opposite each other. Lower the bridge deck vertically, holes facing down, onto all four bearing pads and pegs. Check that every pad contacts the deck and that it does not rock. Do not force a warped or tight assembly.
6. Connect existing roads to the two ground-level entries. Hand-push actual vehicles in both lanes, over every seam and beneath the bridge before play.

Upper route order:

```text
existing — 1 — 2 — 3 — 4 — 5 — DECK — 5 — 4 — 3 — 2 — 1 — existing
                                  │
                           existing lower road
```

The ground ends of `ramp_1` retain the original 3D connector geometry. **Internal ramp joints are tall, profile-matched versions of the old plan shape; they are not interchangeable with ordinary thin road tiles.** The bridge also has a thicker, dedicated deck connection. Keep the numbered order.

橋台は `ramp_5_abutment` と一体です。別の細い橋脚を並べる方式ではありません。The bearing pads carry the deck; the pegs locate it. It is gravity-seated, **not latched against lifting**. Do not glue the removable deck or the coupons. Empty the upper/lower routes before lifting the deck, grip it with both hands, and keep fingers away from the seating pads. Do not carry the full assembly by its rails or bridge deck.

## Japanese reference / 実在する日本の橋

The structural visual reference is **飯田市・市道伊賀良505号橋**, a road-over-road crossing documented and photographed by its designer, 株式会社中央工研. Its published description is a prestressed-concrete simple hollow-slab bridge, **17.2 m long and 5.2 m wide**. The reference photograph shows a shallow concrete deck between substantial abutments/retaining walls above the lower road.

[Designer project page — 市道伊賀良505号橋](https://www.ccer.co.jp/works/?id=works-11)

本モデルはその構成を参考にした遊び用のアレンジで、実橋の精密縮尺模型ではありません。The span is shortened and the road widened to fit the existing toy system. The reference's utility pipe and tall metal fence are omitted; robust solid parapets replace delicate fence details. The ramps, joints and pegs are play/printing adaptations, not copied engineering details. Raised road markings retain the existing kit's visual convention rather than claiming site-specific or regulatory accuracy.

For a clearance scale check, the MLIT explanation includes **4.5 m for ordinary roads**; other road classes have different requirements. The model's 72 mm nominal asphalt clearance corresponds to 4.608 m at 1:64. This is only a dimensional reference, **not a road-code compliance claim**.

[MLIT — 建築限界](https://www.mlit.go.jp/road/sign/pdf/kouzourei_3.pdf)

## Scale and scene audit

Nominal scenery scale: 1:64. Tomica vehicles vary; vehicle envelopes below are explicit assumptions, not measurements of the user's collection.

| Feature | Model mm | Implied real size | Evidence / verdict |
|---|---:|---:|---|
| Nominal bridge seam-to-seam length | 160 | 10.24 m | Reference bridge 17.2 m: deliberately shortened, not an exact replica |
| Road width including margins | 112 | 7.168 m | Existing kit; wider than the reference's 5.2 m |
| Clear lane between raised lines | 43.5 | 2.784 m | Existing markings; a 35 mm body has 4.25 mm nominal margin each side |
| Under-deck height above lower asphalt | 72 | 4.608 m | Dimensionally plausible against the cited ordinary-road 4.5 m reference |
| Height above raised lower markings | 71.6 | 4.5824 m | More conservative toy clearance |
| Nominal opening between bearing posts | 136 | 8.704 m | Structural opening; not the narrowest all-height route corridor |
| Continuous clear corridor including tabs | 129 | 8.256 m | Inward-projecting joints included; 112 mm road leaves 8.5 mm each side |
| Approach run, each side | 800 | 51.2 m | Play adaptation; long but still steeper than many real approaches |
| Added road rise | 78 | 4.992 m | From 2.4 mm ground asphalt to 80.4 mm upper asphalt |
| Deck thickness | 6 | 0.384 m | Print-driven slab; no full-size structural design claim |
| Parapet height / thickness | 16 / 3 | 1.024 m / 0.192 m | Robust model detail, not a measured copy of the real fence |

Classification: **scene-compatible Japanese-inspired toy adaptation; REVIEW as a literal scale reproduction**. `output/scale_audit.json` supplies deterministic conversions and bed checks without inventing surveyed reference ranges. The approximately 1.79 m upper length is a major layout constraint, not a small desk tile.

## Functional, structural and motion checks

### Upper route

Each approach has 24 mm flat landings and a smoothstep rise over the middle 752 mm. Maximum sampled grade is about **15.56%**. This is gentle relative to abrupt toy ramps but still a steep, compressed road representation; it is not claimed to reproduce a public-road gradient.

The exported mesh was sampled at 0.2 mm along both lanes' wheel tracks. A simplified rigid 70 × 35 mm car with 40 mm wheelbase, radius-5 mm wheels, 24 mm track, 15 mm overhangs and 2 mm ground clearance was sampled every 1 mm. Minimum computed belly/bumper clearance is about **1.68 mm**. The other approach is the same geometry rotated 180°. This is a geometric calculation, not a physical drive test, and does not include actual suspension, tire deformation, steering, manufacturing error or all Tomica body shapes. Short connector gaps, if encountered, are explicitly bounded and interpolated only as an upper clearance envelope; counts are recorded in `output/validation.json`.

### Lower route and access

The model has a 129 mm continuous rectangular corridor after accounting for projecting connection tabs. An actual-mesh intersection test sweeps a **128.998 mm wide × 71.599 mm high** volume through the full underpass, allowing tiny contact epsilon. The existing 112 mm road fits inside this corridor. The assumed lower vehicle is 70 × 35 × 55 mm, leaving at least **16.6 mm nominal headroom** even over raised markings. Tall cranes or raised loads need measurement; do not assume every Tomica passes.

There is no centre pier in the lower road. The removable deck gives direct access to retrieve vehicles rather than relying on a child's hand fitting through the opening. No pedestrian walkway, lift mechanism, garage or service equipment is included.

### Seating, load path and removal

- Four non-collinear bearing pads, each nominally 12 × 12 mm, support the bridge at both ends. Net nominal seating area excluding pocket openings is 454.56 mm². Sampled mesh seating gaps are within numerical export precision.
- Pads and pegs are integrated into the large abutment blocks, which stand directly on the table. No adhesive-only support or free-standing slender pier is used. The central clear span is 136 mm between pad faces; the 6 mm deck and side parapets carry the toy-car loads across it.
- The bridge's actual mesh is checked for interference at lift heights 0.001, 0.5, 1.9, 2.2, 10 and 55 mm. Ramp joints, the original road entry, the underpass and fit coupons are checked separately. Results are in `output/release_checks.json`; numerical-volume tolerance is 0.01 mm³, not a printing clearance specification.
- No FEA, deflection, impact, fatigue, pull-out or physical child-use test has been performed. **Never stand, sit or lean on this bridge.** It is not designed to support a child or a hand pressing down. Test with the actual toy cars and intended print settings before use. If seating rocks, stop and resolve warping/fit rather than forcing the deck down.

## Printing and measured material efficiency / 印刷設定と材料比較

Use single-colour PLA, 0.4 mm nozzle, 0.2 mm layers, **3 walls, 5 top layers / 1.0 mm minimum top thickness, 3 bottom layers, gyroid infill**. Infill and support differ by part:

| Part | Quantity | Infill | Support | Estimated g each | Hours each |
|---|---:|---:|---|---:|---:|
| `ramp_1` | 2 | 10% | Normal auto, snug, build plate only | 63.91 | 2.22 |
| `ramp_2` | 2 | 5% | Off | 119.16 | 4.27 |
| `ramp_3` | 2 | 5% | Off | 160.72 | 5.25 |
| `ramp_4` | 2 | 5% | Off | 213.51 | 6.65 |
| `ramp_5_abutment` | 2 | 5% | Off | 230.67 | 6.47 |
| `bridge_deck` | 1 | 15% | Off | 73.20 | 2.14 |

Total, with quantities applied: **1,649.14 g / 51.88 hours**. Baseline: all ramps at 10%, deck at 15%, the same ramp-1 support and all other settings identical: **1,994.60 g / 61.66 hours**. Savings: **345.45 g, 17.32%, about 9.78 hours**. Optional coupons and existing lower roads are excluded. Allow additional filament for physical trials, failed prints and calibration/purge that the slicer estimate may not capture. Multi-colour purging is not included; paint the markings after a single-colour print to keep waste low.

最下段を5%にすると、スライサーが内部の詰め方を変えるため、逆に約0.85 g増えました。そのため最下段は10%を残しています。The high abutment's bottom-open 45-degree cavity trial used 280.37 g at 10%, but 238.28 g at 5%; the original envelope at 5% used only 230.67 g. Therefore the cavity is **not used in any canonical print file**. `lightweight=false` in the source is intentional. The rejected cavity STL is under `slicing/experiments/` for inspection only. Exploratory comparisons used the same settings within each comparison; their initial bed setting was Cool Plate, whereas the final full-set benchmark uses textured PEI. Neither trial printed on a physical machine.

The solid-looking ramp envelopes become low-infill prints in the slicer. **Do not use 100% infill.** Geometry-only `.3mf`/`.stl` files do not automatically apply these settings: enter the table values when slicing on your own printer. `slicing/profiles/` contains the exact flattened comparison settings; these are evidence/reproduction files for the assumed A1, not universal drop-in presets. `slicing/material_comparison.json` records mass, time, bed placement, per-file hashes and warnings. Raw benchmark G-code stays under the local `slicing/runs/` directories and is excluded from the release ZIP; it is not a print deliverable.

全6種類について実際にツールパス生成まで完了し、最終設定で部品のスライサー警告はありません。これは強度試験ではありません。Especially at 5% infill, check top-surface closure, rail strength and abutment/deck behavior in a physical trial before printing both full approaches. Raising infill if required will change the material estimate.

Print the deck with its flat underside down. Its small underside sockets require bridging over 4.6 × 6.6 mm openings. **Ramp 1 needs the listed support under the inherited 1.2 mm-deep underside recess**: with support off, Bambu reports a floating-cantilever warning; automatic snug support clears that warning and adds about 1 g per ramp. Remove it from below before joining the original road. The recess is shallow, so removal and the resulting underside need a real print check. All bearing columns grow from the bed. Inspect socket bridges, thin rail ends, tall-body layer adhesion, elephant foot, top surfaces and warping. No brim was used for the controlled comparison; add one if your printer requires it and account for its material. Do not assume support-free physical success from mesh closure alone.

Raised markings follow the slope. **A single fixed-Z filament swap will not color the whole ramp correctly.** Print in one color and paint the markings, or manually configure surface painting in a compatible slicer. Preview colors are illustrative and do not configure multi-material printing.

First physical trial: coupons → one ground ramp and existing road → both abutments plus deck → remaining ramps. Keep calibration pieces away from children; remove strings/sharp edges. Supervise initial play and watch for pinching when seating/lifting the deck. Child safety and durability are unverified.

## Validation boundary / 検証の範囲

1. **CAD/source:** profiles, nominal dimensions, source-preserved ground interface, seating geometry and assembly order checked.
2. **Exported mesh/bed:** single closed shell per part, consistent winding, positive volume, no non-finite/degenerate triangles, Z=0, actual bounds/contact and 220 mm bed envelope checked. STL numerical noise is welded on a 0.0001 mm grid; only zero-area faces with a sub-0.00025 mm edge can trigger a short-edge collapse. Cleanup is logged and the resulting mesh is revalidated. This is not fit compensation.
3. **Slicer layout/toolpaths:** Bambu Studio `--info` reports manifold geometry. All six main types were sliced using the documented A1 / PLA assumptions, upright on one plate each with at least 5 mm edge margin. Final per-plate warning fields are empty; ramp-1 support is included. Mass and time are slicer estimates. The user's actual printer, bed, material and physical results are unconfirmed.
4. **Physical print and fit:** not performed; coupon tests, socket fit, shrinkage and warping remain open.
5. **Physical motion, strength and play:** not performed. Only the stated geometric simulations and collision/seating checks are complete.

The CAD scale-audit checklist led to the long eased approaches, preserved ground interfaces, true clear-corridor check, four-pad seating, removable access and explicit print decomposition. It does not certify the design as a finished toy product.

## Files and rebuild

- `parts/`: six required part types, quantities above.
- `optional/`: adult calibration pair only.
- `output/overview.png`: complete actual-mesh layout.
- `output/bridge_detail.png`: close-up of the crossing.
- `output/assembly_exploded.png`: deck removal/seating view.
- `output/*VIEW_ONLY.3mf`: viewing scenes only; the full assembled model is too large for the assumed bed.
- `model.scad`: editable geometry, using `reference/straight.stl`.
- `build.py`: exports parts, generic 3MFs, previews and numeric route/scale reports.
- `verify_release.py`: checks interfaces/seating/removal, then creates the SHA-256 manifest and ZIP.
- `slicing/material_comparison.json`: full-set baseline and selected settings, with actual slicer estimates.
- `slicing/benchmark.py`, `slicing/compare_set.py`: local slicing reproduction; they do not connect to a printer.
- `slicing/experiments/`: rejected cavity geometry, inspection only; do not substitute it for `parts/`.

Rebuild on this Mac with OpenSCAD (CGAL for parts, Manifold for collision checks), NumPy, Pillow and Bambu Studio installed:

```sh
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 build.py
python3 slicing/compare_set.py
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 verify_release.py
```

The release check also compares the reference to the sibling `tomica-road-kit-v5/straight.stl` in this workspace. Original files are never overwritten. Rerun the release script after changing documentation so the ZIP and manifest remain current.
