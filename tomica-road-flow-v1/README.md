# Gentle 30° curve + shallow S-bend / 自然につながる道路

Canonical directory / 保存先:
`./tomica-road-flow-v1`

Two eased 15° modules build the requested **30° bend** and **shallow S-bend**. These are flat road models, not new hills. They connect to the existing v5 roads and the terrain kit at the same nominal asphalt height. Original files and previously printed parts do not need replacement.

## Print files and quantities / 印刷するもの

| Layout | `parts/bend_left_15.3mf` | `parts/bend_right_15.3mf` | Assembled footprint, mm |
|---|---:|---:|---:|
| 30° curve / 緩い30°カーブ | 2 | 0 | 354.70 × 186.16 × 2.8 |
| Shallow S-bend / 緩いS字 | 1 | 1 | 346.52 × 153.54 × 2.8 |
| Both layouts at the same time | 3 | 1 | Two separate layouts above |

Matching STLs are included; choose **either STL or 3MF**, not both. To follow either supplied assembly by rearranging parts, keep two left modules and one right module. The quantities above describe the supplied assembly orientations, not every possible rotation/reuse arrangement.

| Individual print | Mesh bounds, mm | Bed assumption |
|---|---:|---|
| Left 15° | 199.105 × 130.862 × 2.8 | 220 × 220 mm, 5 mm edge allowance |
| Right 15° | 187.756 × 130.862 × 2.8 | 220 × 220 mm, 5 mm edge allowance |

**180 mm角ベッドには、同梱の向きでは収まりません。** Do not scale down to fit; that changes the connectors. Position each part at least 5 mm from bed edges in the slicer. The printer model is not known; 220 mm is an explicit assumption, not a verified user machine. Parts are saved at Z=0 with non-negative XY coordinates.

`output/curve_30_VIEW_ONLY.3mf` and `output/s_bend_VIEW_ONLY.3mf` are assembled geometry for viewing, **not print plates**. Their overall lengths exceed the assumed bed. Only print the files in `parts/`. Other STLs in `output/` are validation intermediates, not extra parts.

## Assembly / 組み立て

1. Place the first left module face up, with the initially straight end to the left, as in `output/comparison.png`.
2. For the 30° layout, connect a second left module along the first module's 15° exit direction. The final exit direction is 30° from the entry.
3. For the S layout, connect a right module instead. The final exit is parallel to the entry, laterally offset by about 41.54 mm.
4. Place both on a flat table and engage the old tabs/sockets without force. No glue, pins, screws, or separate joiners are required by the design. First check physical fit with your printer/material.

印刷済みの90°カーブを加工する必要はありません。新しいパーツを追加するだけです。The connector geometry is retained, but the road no longer follows the old rectangular layout grid: 160 mm refers to centreline distance between a module's seams, **not** its straight-line displacement. A rectangular loop may need a different arrangement to close.

## Japanese reference and design choices

The real-road reference is **芦ノ湖スカイライン**, using its winding mountain-road character as described by the operator and its official route guide:

- [Official operator homepage](https://www.ashinoko-skyline.co.jp/)
- [Official route guide](https://www.ashinoko-skyline.co.jp/about/route/)
- [Official description of its mountain-road curves](https://www.ashinoko-skyline.co.jp/about/rule/)

日本に実在する道路の「地形に沿って曲がる」構成を参考にしています。ただし公式図は模式図であり、測量データではありません。This is a play-adapted design, **not an exact replica of a named bend**, and its radii, 15°/30° angles, widths and markings are not claimed to reproduce that site or comply with road-design regulations.

Each module has 24 mm of straight approach at either end. Heading changes smoothly from 0° to 15° over the middle 112 mm, using `θ = 15° × (3t² − 2t³)`. Curvature tends to zero at both ends; this is a smoothstep transition, not a surveyed clothoid. The S-bend has a gentle straight transition between its opposite bends. There is no banking or elevation change in this release.

The source `tomica-road-kit-v5/straight.stl` supplies both complete connector ends. A copy is in `reference/`; its SHA-256 is recorded. The bend is generated only between the ends, so the tabs/sockets are rigidly translated/rotated, not stretched or mirrored. Source widths, nominal 2.4 mm asphalt and 0.4 mm raised markings are retained. The central underside is solid down to the bed; original end cavities remain.

## Scale and use audit / 縮尺と遊びやすさ

Nominal scale: 1:64 scenery. Actual Tomica dimensions vary; the test car below is an assumption, not a measured user vehicle.

| Feature | Model mm | Implied full size | Reference / verdict |
|---|---:|---:|---|
| Road width including margins | 112 | 7.168 m | Existing v5 mesh; compatible with that scene |
| Clear lane between raised lines | 43.5 | 2.784 m | Existing marking positions; fits the stated test body on sampled paths |
| One module centreline length | 160 | 10.24 m | Toy module choice, not a site measurement |
| Both-module centreline length | 320 | 20.48 m | Toy layout choice |
| Minimum centreline radius | 285.21 | 18.25 m | Calculated smoothstep design; real-site radius unknown |
| Smallest lane-centre radius | 261.96 | 16.77 m | Calculated inner-lane offset; not a traffic-design certification |
| Raised line width / height | 3 / 0.4 | 0.192 m / print feature | Existing toy convention; height is manufacturing exaggeration |

Classification: **scene-compatible toy adaptation; uncertain as a strict reproduction of the real road**. We have no surveyed curve dimensions. `output/scale_audit.json` records deterministic conversions and the 220 mm bed check without inventing reference limits.

### Route and vehicle evidence

- Test body: 70 × 35 mm rigid rectangle, centred on each lane and aligned to its tangent. Its perimeter is sampled at 1 mm; poses at 1 mm; the route centreline uses 0.5 mm segments with point-to-segment distance. The minimum sampled margin to raised lane markings is about **2.12 mm** across both layouts and lanes. This is a nominal geometric allowance, not a manufacturing tolerance guarantee.
- Actual exported triangle surfaces are separately sampled under four wheel-centre tracks: 40 mm wheelbase and 24 mm track, poses every 2 mm in both lanes. Existing straight neighbours are included to fill the interlocking end sockets. Results and sample counts are in `output/release_checks.json`.
- Each layout has 1,288 wheel-track samples. Two land over inherited connector-clearance gaps, not a solid surface. Both sides of these sampled gaps have actual mesh support within 0.3 mm along travel; for a simplified radius-5 mm wheel this bounds the local dip at about 0.0091 mm. This is a sampled geometric check, not a continuous or physical rolling test; the gaps were not silently filled in the calculation.
- The road is flat at Z=2.4 mm. There is no new grade or crest to test. Body clearance, actual steering, tire width/contact, suspension, speed and child hand-guidance are not physically validated. Oversize cars and trailers need their own check.
- Both module seams are checked for positive-volume interference, with a 0.01 mm³ allowance for numeric STL/Boolean residue only. End-region mesh surfaces are compared back to the original, with a 0.0001 mm sampled-distance limit.

The design has an open top and no walls, roofs, movable parts or removable small connectors. Vehicles can be reached directly by hand. Finger-access mechanisms, service access, multi-level supports and parking bays are not applicable. The broad central underside rests on the table/bed; thin inherited end tabs remain the likely repeated-assembly weak point. Impact strength and child safety are not certified.

## Print starting point / 印刷と最初の確認

Assumptions, **not a sliced profile**: PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15% infill, road face up. At this small thickness, top/bottom settings may make much of the part effectively solid. Inspect first-layer adhesion, retained end-cavity bridges, thin tabs, elephant foot and any support cleanup. Do not assume support-free success solely from the closed mesh. Use a brim only as required, and clean sockets without enlarging them blindly.

These roads are flat, so a carefully configured color change above Z=2.4 mm can color the raised markings; single-color printing plus paint is also possible. Preview white is only suggested paint. The generic 3MF files contain no filament assignments, printer settings or G-code.

まず1枚を印刷し、既存道路との接続を両端で試してください。Then hand-push the longest/widest actual cars across both ends, the centre seam and both lanes. Check rubbing, snagging and warping before printing a whole layout. Start supervised, remove sharp strings/edges, and avoid forcing thin tabs. Physical results remain open until tested.

## Validation levels and deliverables

1. **CAD/source:** end geometry retained; 15° module/30° assembly/S exit angles; eased heading and nominal scale checked.
2. **Mesh/bed:** closed, consistently wound, positive-volume single-shell parts; finite/nondegenerate triangles; Z=0; dimensions and bed contact; 3MF millimetres and bounds; 220 mm bed envelope checked. Export noise is welded on a 0.0001 mm grid (0.1 micron), with collapsed triangles/opposite zero-thickness pairs removed and every resulting mesh rechecked. Cleanup logs record maximum movement; this is not a physical tolerance adjustment.
3. **Slicer:** Bambu Studio `--info` imports report manifold geometry. **Toolpaths, actual printer profile, supports and adhesion have not been checked by slicing.**
4. **Physical print/fit:** not performed.
5. **Motion/strength/play:** sampled geometric route checks only; physical movement, durability and child use not tested.

Release verdict: **ready for test print, not physically validated**. The CAD scale audit drove the gentler radius, long straight connector approaches, two-piece print decomposition, and explicit route/bed checks.

Print files: `parts/`. Assembly previews and evidence: `output/`. Editable source: `model.scad`, generated `path_data.scad`, and `build.py`. `reference/straight.stl` is a rebuild input, not a required extra print. `manifest.json` lists package hashes.

## Rebuild on this Mac

Requires OpenSCAD with CGAL and Manifold backends, Python + NumPy/Pillow, and Bambu Studio for import checks. CGAL builds the parts; Manifold checks seam intersections:

```sh
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 build.py
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 verify_release.py
```

The build is self-contained using the copied reference. The release script additionally compares it with the original sibling `tomica-road-kit-v5` directory on this workspace, checks the geometry archives, and creates `tomica-road-flow-v1.zip`. Run it again after changing the README or other package files so the manifest and ZIP match.
