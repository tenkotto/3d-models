# Terrain roads v1 — 日本の道路を参考にした起伏パーツ

Save directory / 保存先:
`./tomica-road-terrain-v1`

Three printable prototypes extend the existing `tomica-road-kit-v5` system. Originals are unchanged. These are scenery-inspired toy adaptations, **not surveyed replicas** of the real roads below.

## Print files / 印刷するファイル

Each variant is one piece. Print one of each desired type; STL and 3MF are alternatives, not separate components.

| Model | Canonical file (quantity) | Approx. overall mm | Extra road rise |
|---|---|---:|---:|
| Gentle hill / ゆるい丘 | `parts/gentle_hill.3mf` (1) | 191 × 112 × 6.8 | 4 mm |
| Rolling road / 2つの小さな起伏 | `parts/rolling_road.3mf` (1) | 191 × 112 × 4.30 | 1.5 mm |
| Hill curve / 起伏付き90°カーブ | `parts/hill_curve.3mf` (1) | 151.5 × 151.5 × 4.30 | 1.5 mm |

Matching `.stl` files are provided in `parts/`. Generic 3MF files contain geometry only: no printer profile, supports, filament assignment, or G-code. `plates/*_220bed.3mf` contain the same individual parts shifted 5 mm from the XY origin; they are not additional parts.

**直線2種類は180 mm角ベッドには入りません。** With a 5 mm edge allowance, the straight parts need at least 201 × 122 mm of usable rectangular space; the curve needs 161.5 × 161.5 mm. A 220 × 220 mm bed is the documented assumption, not a confirmed user printer. Do not shrink the models to fit: that changes the connectors. No split version is included.

`output/comparison_view_only.3mf` is an arranged comparison scene, NOT a print plate. PNG images are rendered from the final exported meshes without vertical exaggeration; white is suggested paint only.

## Japanese references / 実在する日本の道路

- **Gentle hill and rolling road:** 上富良野町・町道西11線「ジェットコースターの路」. Its rolling straight-road character is the reference, not its exact profile. [Official Hokkaido tourism page](https://www.visit-hokkaido.jp/spot/detail_10167.html), [Tokachidake Geopark](https://tokachidake-geopark.jp/geoname/1816/).
- **Hill curve:** 芦ノ湖スカイラインの山間を巡る道路景観. [Kanagawa official tourism guide](https://visitkanagawa.jp/media/Za8WOzftI9ysABL85l147QBEHbWdLRpvHKXJdRrJ/180_ashinokoskyline_j.pdf). The 90° footprint is inherited from the existing toy road; it does not copy a specific surveyed bend.

実物の勾配・曲率・標示寸法をそのまま縮尺化したものではありません。既存道路との接続と車体の腹擦りを優先し、起伏を小さく調整しています。White edge lines and a broken centre line retain the existing Japanese-road visual language; this is not a road-marking compliance model.

## What was inspected and retained

Existing `straight`, `straight_half`, `curve`, `cross`, and crossing variants were reviewed through their files/source documentation. The actual `straight.stl` and `curve.stl` meshes are the geometry inputs. Their unchanged copies live in `reference/`; the older Downloads v4 source was unavailable, so the build does not depend on it.

- Straight pitch: 160 mm; width: 112 mm; endpoint asphalt height: 2.4 mm; markings: 0.4 mm proud.
- Existing end tabs/sockets are retained. New central terrain is merged into the body; the central underside is filled to Z=0 for printability.
- The original end underside cavities remain. No replacement of already printed roads, screws, glue, or loose joiners is required by the design. Actual fit remains a test-print check.
- 坂の開始・終了は理論上勾配ゼロ。出力メッシュでは細かい直線分割で近似しています。No abrupt raised seam is introduced into the driving surface at the connection ends.

## Scale and function audit

Nominal scale is 1:64 scenery; Tomica vehicle sizes vary. `output/scale_audit.json` is the deterministic conversion/bed report. No official dimensional range was invented to turn an unverified reference into a PASS.

| Feature | Model mm | Implied full size | Basis and verdict |
|---|---:|---:|---|
| Straight connection pitch | 160 | 10.24 m | Existing mesh; retained |
| Road width including margins | 112 | 7.168 m | Existing mesh; compatible scenery width |
| Clear lane between raised lines | 43.5 | 2.784 m | Existing line positions; 35 mm car has 8.5 mm total lateral allowance on a straight |
| Edge/centre line width | 3 | 0.192 m | Existing toy marking; not regulatory validation |
| Hill extra height | 4 | 0.256 m | Play-tuned, not site survey |
| Smaller extra height | 1.5 | 0.096 m | Play-tuned, not site survey |
| Curve centre radius | 80 | 5.12 m | Existing toy radius; REVIEW for realistic public-road scale and long cars |
| Original minimum skin/marking height | 1.2 / 0.4 | Manufacturing feature | Not scaled pavement construction |

### Vehicle checks / 車体の通過

The straight-road calculation uses a **hypothetical** 70 × 35 mm car, 40 mm wheelbase, 5 mm wheel radius, 24 mm wheel track, 15 mm overhangs, and 2 mm flat-ground body clearance. It samples the actual STL tire-track surfaces at 0.1 mm and car poses at 0.5 mm, using a rolling-circle contact envelope. Adjacent flat original tiles are assumed to fill the end sockets and provide a 2.4 mm-high continuation. The model does not include suspension, flexible tires, all tire-width effects, manufacturing error, or every Tomica shape.

- Gentle hill: minimum sampled underside clearance **0.79 mm**, maximum sampled grade **10.56%**.
- Rolling road: minimum sampled underside clearance **0.47 mm**, maximum sampled grade **7.92%**.
- Hill curve: actual-mesh longitudinal profiles are checked in `output/validation.json`; full turning rigid-body clearance is **not** validated. At inner-lane centre radius 56.75 mm, a 70 × 35 mm body has an outer corner radius about 82.09 mm versus the 78.5 mm centre-line edge. **内側車線では大きい車が中央線をまたぐため、2台の同時すれ違いを保証しません。** Use a small car or take turns; the original tight radius is the limiting factor.

These are positive results for the stated simplified straight-road model, not physical driving approval. Low-clearance or long-wheelbase cars can still scrape. Hand-push testing is required; no downhill speed or free-rolling performance is claimed.

## Printing and first test

Starting point only: PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls, flat Z=0 orientation. Confirm settings in your own slicer. Central terrain is a closed solid envelope; slicer infill controls its interior. Inspect retained end-cavity bridges, first-layer adhesion, thin tabs, and top-surface stair stepping. Use a brim if needed, keeping it clear of sockets after removal. Support-free performance has not been verified.

白線は起伏に沿って高さが変わります。**固定Zで1回フィラメントを交換する方法は使えません。** Print in one color and paint the raised markings, or manually configure surface painting in a compatible slicer. Preview colors do not configure multi-material printing.

Start with one gentle hill if the bed fits: it has more simulated belly clearance than the rolling road. First fit each end to an existing straight without force, then hand-push the lowest/longest actual cars in both lanes and directions. Check entrance, crest, exit, underbody, bumper and tire clearance. Try the curve alone before using it for two-way traffic. Remove sharp strings/edges and supervise initial play. 子ども向けの耐久性・安全性認証や、落下・衝撃試験は行っていません。

## Validation levels / 検証の範囲

1. **CAD/source:** parameterized heights, preserved end zones, input hashes, Japanese reference attribution.
2. **Exported mesh/bed:** closed consistently wound single-shell STLs, positive volume, no degenerate triangles, Z=0, actual dimensions/contact areas, 220 mm bed envelope. Exact opposite duplicate face pairs are cancelled only if present; no vertex relocation/hole filling is performed. Logs record this.
3. **Slicer import:** Bambu Studio `--info` geometry checks; **not toolpath slicing**. Per-part logs included.
4. **Physical print/fit:** not done. Socket tolerances, warping, bridges and adhesion remain open.
5. **Motion/strength/play:** simplified straight-car calculation only. Actual turning, multiple cars, durability and child use remain unverified.

The overall release status is **printable prototype / REVIEW**, not a physically validated product. The CAD audit led to preserving the old interfaces, lowering the waves, and explicitly flagging the inherited tight curve.

## Rebuild

Requires OpenSCAD with CGAL, Python with NumPy and Pillow, and Bambu Studio for the optional import check. On this Mac:

```sh
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 build.py
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 verify_release.py
```

`model.scad` is the editable geometry; `build.py` exports and renders it. `check_connections.scad` compares retained end zones by Boolean symmetric difference, with a 0.0001 mm³ numerical-residue tolerance for float32 STL re-tessellation. `verify_release.py` checks 3MF archives and creates the ZIP and SHA-256 manifest. The reference files are rebuild inputs, not additional new parts to print. Diagnostics in `output/` are not print files.
