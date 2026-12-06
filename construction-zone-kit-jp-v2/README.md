# Construction-zone kit — Japan-reference v2

Canonical revision: **construction-zone-kit-jp-v2**. The original `construction-zone-kit-v1` is unchanged.

保存場所：`./construction-zone-kit-jp-v2`

This revision uses named products actually sold or used in Japan as design references. It is a simplified, nonfunctional miniature, not an exact product replica or a manufacturer-approved model. [REFERENCES.md](REFERENCES.md) records each source and deliberate departures.

## Start here / 印刷するファイル

- `parts/*.stl`: 12 main part types, 25 pieces including the organiser. Print the quantities below.
- `plates/*.3mf`: six **geometry-only, single-material** print layouts. Plate 00 is an extra fit trial, not part of the 25-piece count. Plate 05 is optional storage.
- `optional/sign_blank.stl` + `output/decals_100percent.svg`: an alternative to printing tiny raised Japanese lettering. Replace both sign bodies with this blank if using decals.
- `output/assembly_VIEW_ONLY.3mf` and `output/storage_VIEW_ONLY.3mf`: assembled viewing scenes. **Do not print these scenes as supplied.**
- `output/kit_preview.png`, `japanese_detail.png`: renderings of the actual exported meshes. Colours illustrate painting, not supplied multicolour printing instructions.

3MFにはプリンター設定・サポート・G-codeを含めていません。プレビューの色は塗装例です。180×180 mmのベッドを仮定し、部品間隔5 mm・端から5 mm以上を確認しました。ブリムやサポート追加後の占有面積はスライサーで再確認してください。

## Main parts / 数量・印刷姿勢での外形

| STL stem | Qty | X × Y × Z mm | Notes |
|---|---:|---|---|
| cone | 8 | 6 × 6 × 11 | Togu GSU-70R reference; red square base |
| foot | 4 | 10 × 14 × 4 | Functional adapter, retains the v1 socket interface |
| barrier | 4 | 19 × 8 × 13 | Togu AB-1 A-frame; fixed open, not hinged |
| sign_work | 1 | 10.2 × 25 × 3.4 | Yellow SL-style 工事中 sign; print face up |
| sign_closed | 1 | 10.2 × 25 × 3.4 | White SL-style 通行止 sign; print face up |
| arrow_left | 1 | 14.1 × 5.6 × 7.6 | Low red/white ABS-RW-style board |
| arrow_right | 1 | 14.1 × 5.6 × 7.6 | Opposite arrow, separate piece |
| signal_stop | 1 | 11 × 33 × 9 | SO2501-DAR reference; print on its flat back |
| signal_go | 1 | 11 × 33 × 9 | Same geometry; paint the active indication differently |
| road_plate | 1 | 47.625 × 23.8125 × 1 | Japanese 5×10 steel plate; bevelled, thickened |
| generator | 1 | 8 × 4.6 × 6.7 | Honda EU18i proportions; very small decorative prop |
| storage_tray | 1 | 160 × 119.2 × 25.2 | MEIHO-inspired functional organiser; not 1:64 |

## Efficient print order / 無駄を減らす順番

1. **00_fit_trial**: one cone, a work sign, three socket clearances and a test stem. Check the Japanese lettering, base stability and fit before batch printing.
2. **01_cones_feet**: repeat the validated cone and foot geometry. Four existing v1 feet may replace the four new ones if the real fit is satisfactory.
3. **02_signs_signals**: check the flat-back orientation, raised markings and solar-panel wedge. Use blank signs with decals if lettering is lost in slicing.
4. **03_barriers_support_required**: start with one barrier. Add supports below the horizontal rails/apron and inspect removal strength before printing the remaining three.
5. **04_equipment**: arrow boards, road plate and generator. Check the small handle opening and arrow-board hand slot in layer preview.
6. **05_storage_optional**: print last, or keep the existing v1 tray. The new tray accommodates all 24 loose pieces by non-overlapping bounding-box checks; two cells remain spare.

組立：看板2枚・信号機2本の4×3 mmの差込部を台座へ3 mm挿入します。標準穴は4.4×3.4 mm（片側0.2 mmクリアランス）。実機の収縮・押出量次第で変わるため、きつい場合は無理に押し込まず試験用の穴サイズを比較してください。Aバリケードと矢印板には別台座を使いません。旧版の連結機構は廃止しました。

## Printing and painting / 印刷上の注意

- The supplied orientations put every individual STL at Z=0. Signs/signals lie on their backs; barriers, cones, arrow boards and generator stand on their bases.
- **Barriers require support review and added supports.** Their rails span roughly 16 mm with thin legs; this is not a support-free design. Test support removal and strength before children handle them.
- Fine glyph strokes, solar grid lines and generator vents are smaller than a typical 0.4 mm extrusion line. They may disappear or merge. A fine nozzle or decals may improve appearance, but no nozzle/layer/material combination has been physically validated here.
- The SVG label sheet is 100 × 80 mm. Print at **100% / Actual size**, disable “Fit to page,” and measure the 20 mm calibration line. Japanese lettering is outlined and does not require the source font. Cut the two sign labels to 9 × 20.8 mm. Barrier labels are 17 × 3.7 mm; use thin film or paint because their surface is already raised.
- STOP/GO models do not light up or switch mechanically. Their meshes are identical; red X versus blue-green up-arrow is a paint choice. Optional `30`/`00` stickers suggest a static waiting-time display.
- The steel plate is free-standing, not connected to road-tile joints. Its top is 1 mm above the play surface; wheel passage and sliding resistance require an actual Tomica test.

**安全面：これは安全認証済みの玩具ではありません。小さな部品、折れやすい突起、取り外せるラベルがあります。3歳未満や物を口に入れる子には渡さず、大人の監督下で使用してください。印刷後にバリ・割れ・尖り・部品の脱落を確認してください。**

## Validation boundaries / 検証範囲

`output/validation.json` records dimensions, positive volume, consistent winding, one connected shell, closed edges, nondegenerate triangles, Z=0 and bed contact for all 16 STL variants. It also checks plate spacing, BOM counts, the insertion envelope and disassembled storage bounds. `output/import_validation.json` records Bambu Studio geometry imports, not slicing.

CAD/mesh checks do **not** prove printability, strength, physical fit, paint safety, toy safety, wheel clearance or material compatibility. No printer profile, G-code, physical print or assembly was tested. The nominal 1:64 scale excludes the reusable base adapters and functional storage tray; deliberate thickness/width changes are documented in REFERENCES.md.

## Rebuild

Requirements: OpenSCAD, Python 3 with NumPy and Pillow. The Japanese CAD text uses macOS Hiragino Sans W8. Fonts are not included. On other systems install an appropriate licensed Japanese font and change `font_jp`/the label text font if required; rebuilding with another font can change glyph geometry. Existing STL files do not require any fonts.

```sh
python3 build.py
python3 tools/make_labels.py
python3 tools/release.py
```

The macOS scripts use the x86_64 OpenSCAD binary through `arch`; the tray uses CGAL to avoid a degenerate coplanar triangulation encountered in the other backend. Export logs are retained. The release script imports all plates with Bambu Studio, validates their mesh counts, then creates and tests the distributable ZIP. Downloaded reference photos/HTML remain local and are not redistributed in that ZIP.
