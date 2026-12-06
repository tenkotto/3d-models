# Flat-bottom Tomica roads / 道路の裏面を平らにした修正版

Canonical folder:
`./tomica-road-flat-bottom-v1`

**Use `parts/` for new prints.** This collection fills the inherited 1.2 mm underside recesses in 12 road types. It also includes five unchanged overpass types so the complete overpass can be assembled from one folder. All 17 main types were sliced with **supports OFF**, with no support paths and no per-plate warnings under the documented comparison profile. Physical printing is not yet verified.

裏面の凹みを埋め、道路の接続穴・低い接続用の段・道路面の高さを維持しました。元のフォルダと印刷済みの部品はそのまま使えます。全種類を印刷する必要はありません。使いたい道路だけを選んでください。

![Actual STL underside comparison](output/underside_before_after.png)

## Print files / 印刷用ファイル

Every `.3mf` has an equivalent `.stl`; they are alternatives, not extra pieces. The 3MF files contain geometry only. Apply the settings below in your own slicer.

| Folder | Files, without extension | Change / quantity |
|---|---|---|
| `parts/v5/` | `straight`, `straight_half`, `straight_crosswalk`, `cross`, `cross_crosswalk`, `curve` | Six existing flat-road varieties; choose quantities for your layout |
| `parts/flow/` | `bend_left_15`, `bend_right_15` | Gentle 15-degree modules; L + L makes 30 degrees, L + R makes an S bend |
| `parts/terrain/` | `gentle_hill`, `rolling_road`, `hill_curve` | Existing height variations, now with flat undersides |
| `parts/overpass/` | `ramp_1` | Revised flat underside; print 2 for a full overpass |
| `parts/overpass/` | `ramp_2`, `ramp_3`, `ramp_4`, `ramp_5_abutment` | Unchanged copies; print 2 each for a full overpass |
| `parts/overpass/` | `bridge_deck` | Unchanged copy; print 1 for a full overpass |

`curve` and `hill_curve` are the historical 90-degree versions, included only as repaired existing options. For the gentler bends you prefer, use `parts/flow/`. No new 90-degree road design was added.

**立体交差は計11個です。** 地面側から `1 → 2 → 3 → 4 → 5 → 橋 → 5 → 4 → 3 → 2 → 1` の順に並べます。反対側の坂道は同じ部品をテーブル上で180度回転し、裏返さずに使います。下の道路を先に置き、橋を最後に4つの受け座へ上から載せます。

The bridge deck intentionally retains its 2.3 mm-deep locating pockets and existing edge details. **It is not a completely featureless flat underside.** Those pockets locate the removable deck on its pegs; they were sliced without supports in the stated profile. They should not be filled. The assembled upper route is 1791 mm long, 112 mm wide and 96.4 mm high. Lower-road clearance is nominally 72 mm above asphalt / 71.6 mm above raised markings.

## What changed / 修正内容

- The road body's section at Z=2 mm is extended down to the bed to fill the nonfunctional underside cavity. Existing low connector ledges remain at their original height.
- Overlapping road and marking shells in the two crosswalk inputs are united into one closed mesh.
- The four-way crosswalk originally had white-stripe overhangs across connector openings. Only the unsupported portions outside the road body's outline are trimmed, so the openings remain usable. Small unsupported corner remnants in the two historical curve types are also trimmed.
- Road profiles, lane widths, main dimensions and markings on the supported road surface remain unchanged within the mesh tolerances in `output/validation.json`.

接続穴を埋めて大きな板にしたわけではありません。直線・坂道・緩いカーブの互換性を保つため、穴の形状と接続用の段を確認しています。旧版をすでに印刷していれば、交換は必須ではありません。今後の印刷にこの平底版を使ってください。

## Print settings / サポートを付けない設定

Comparison profile: Bambu Studio 02.09.01.70, assumed Bambu A1, 0.4 mm nozzle, Generic PLA, textured PEI plate, 0.2 mm layers, 3 walls, 5 top layers / minimum 1 mm top thickness, 3 bottom layers, gyroid infill. The user's actual printer is unconfirmed.

| Parts | Infill | Supports |
|---|---:|---|
| v5, flow, terrain, overpass `ramp_1` | 10% | **OFF** |
| Overpass `ramp_2–5` | 5% | **OFF** |
| `bridge_deck` | 15% | **OFF** |

Keep the supplied orientation, Z=0, and 100% scale. Each part fits an assumed 220 × 220 mm bed with at least 5 mm margin; some do not fit a 180 mm bed. Actual per-file dimensions and grams are listed in `PRINT_SETTINGS.txt` and `output/validation.json`. Do not scale connectors to fit a smaller printer.

No brim was used for the controlled comparison; add one only if your own adhesion requires it and account for the additional material. Single-colour printing followed by painting the lines avoids multi-colour purge waste. The slope markings cannot all be coloured correctly by one fixed-height filament swap.

サポートを付けた旧版 `ramp_1` は約63.91 g、新しい平底版はサポートなしで約63.30 gというスライス見積もりです。立体交差全11個は約1,648 gです。一般の薄い道路は肉抜きを埋める分、材料が増える場合があります。全道路の材料が減るという意味ではありません。

These are slicer estimates, not measured print weights. Inspect the first layer and top closure on your printer. Start with one straight road and the revised `ramp_1` against an existing road; check the connector fit and remove elephant foot if present. For the overpass, test both abutments with the deck before printing the complete approach set. Fit, warping, strength and child-play durability remain unverified.

## Scale, function and reference audit

This is an underside manufacturing revision of the existing 1:64 scenery. No new full-size survey or exact-replica claim is made. Existing Japanese references are retained: the rolling-road character of [上富良野・ジェットコースターの路](https://www.visit-hokkaido.jp/spot/detail_10167.html), the winding-road character of [芦ノ湖スカイライン](https://www.ashinoko-skyline.co.jp/about/route/), and the abutment/deck arrangement of [飯田市・市道伊賀良505号橋](https://www.ccer.co.jp/works/?id=works-11). The toy geometry is adapted to existing connectors and vehicles.

| Feature | Model | At 1:64 | Reference / verdict |
|---|---:|---:|---|
| Nominal straight connection pitch | 160 mm | 10.24 m | Existing system retained |
| Standard road width | 112 mm | 7.168 m | Existing two-lane scene size retained |
| Overpass nominal clearance | 72 mm | 4.608 m | Existing geometry retained; measure actual tall toys |
| Filled underside depth | 1.2 mm | 76.8 mm | Manufacturing feature, not a full-size road detail |

The CAD scale-audit review focused on unchanged routes/heights, unobstructed connectors, flat bed contact, existing deck access and print completeness. Filling the underside does not change the previously evaluated ramp slopes or upper vehicle paths. The bridge remains removable and gravity-seated; no latch or load rating is added. The long approach footprint remains a layout constraint. This is suitable for a **test print**, not physically approved as a finished toy.

## Verification / 検証範囲

1. **CAD/source:** original STL inputs are frozen under `reference/`. Boolean checks compare the modified shape with those inputs: permitted fill below the old cavity ceiling, retained road surfaces, and the combined low/high connector outline. The crossed white-stripe overhang is explicitly excluded from preservation outside the road outline.
2. **Meshes/bed:** all 17 main types have a closed, consistently oriented single shell, finite nondegenerate faces, Z=0 and checked dimensions. Road-bottom maps at 0.5 mm spacing show no recesses. Exact downward-facing triangles are also checked; remaining boundary slivers are under 0.0002 mm wide, from float32 export/welding. Bridge locating pockets are the documented exception.
3. **Slicing:** all 17 types completed toolpath generation with supports OFF, zero support-feature time and empty per-plate warning fields under the stated profile. The output geometry hashes are matched to the sliced files.
4. **Physical print/fit:** not performed.
5. **Motion/strength/play:** not physically tested. A slicer pass does not establish strength or child safety.

The mesh weld uses a 0.0001 mm grid. Collinear zero-area triangles are repaired by splitting an adjacent edge while retaining meaningful vertices; any additional edge collapse must preserve all incident face planes and orientation. Cleanup is logged. Whole-surface Boolean numerical residues are bounded at 0.2 mm³, independently checked against sampled top-height differences below 0.0002 mm. These numerical thresholds are not physical fit clearances.

## Files and rebuilding

- `parts/`: the only main print files; use the table above for quantities.
- `output/underside_before_after.png`: actual underside comparison.
- `output/parts_overview.png`: right-side-up views of the 12 revised road types; suggested paint only.
- `output/validation.json`: mesh, underside, surface-preservation and slicer evidence.
- `reference/`, `reference_components/`: source inputs, not additional prints.
- `output/*DIAGNOSTIC.stl`: geometry differences, never print these.
- `slicing/runs/`: local benchmarking data. Machine-specific G-code and caches are excluded from the ZIP and are not print deliverables.

Rebuild with OpenSCAD, Bambu Studio, NumPy and Pillow available on this Mac:

```sh
python3 build.py
python3 slicing/slice_all.py
python3 verify.py
python3 preview.py
python3 package.py
```

`build.py` supplies the correct source components and per-part clipping options to `model.scad`. The included frozen inputs let the archive rebuild without relying on the original sibling kit directories. Generic geometry-only 3MFs do not contain your printer settings or ready-to-run G-code.
