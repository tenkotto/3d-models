# Six-space parking lot / 6台用駐車場

**Latest version / 店舗幅に合わせた最新版:** See [parking_300/README.md](parking_300/README.md). It has six scale-corrected 42 mm-pitch bays centered on a 300 mm base, an 18 mm smooth entrance ramp, and two 150 × 128 mm printable halves. 以下は旧216 mm幅モデルの説明です。

A printable parking lot for 1/64-scale toy-car play, with six side-by-side bays, raised white markings and six yellow wheel stops. The preview is rendered from the exported CAD mesh.

1/64スケールのトミカ遊び用に、横一列の6区画と前面通路を設けています。寸法はすでに模型サイズです。スライサーでは **100%・mm単位** で読み込み、さらに1/64へ縮小しないでください。

| Feature / 項目 | Dimension / 寸法 |
| --- | --- |
| Overall / 全体 | 216 × 128 × 6 mm |
| Base / 土台 | 3 mm thick; rounded corners R3 mm |
| Bay pitch × depth / 区画ピッチ×奥行 | 34 × 78 mm |
| Clear width between lines / 枠線間の有効幅 | 32.8 mm |
| Approach lane / 前面通路 | 38 mm + 6 mm front margin |
| Markings / 枠線 | 1.2 mm wide, 0.6 mm above base |
| Wheel stops / 車止め | 22 × 4 × 3 mm each, sloped sides and ends |

The layout assumes cars approximately 30 mm wide and 70 mm long or smaller. These are design assumptions, not measurements of your cars. The approach lane is for placing and moving toys; it does not represent a verified steering path.

トミカの実寸やタイヤ位置は車種によって異なるため、手元の車で確認してください。車止め手前から区画入口までは67 mm、車止めの奥から後方の枠線までは約6.4 mmです。全長だけでなくタイヤ位置・前後の張り出しで停めたときの位置が変わります。

## Files / ファイル

- `output/parking_6.stl`: one watertight solid for single-color printing and painting.
- `output/parking_6.3mf`: the same solid with surface colors and millimeter units. This is a geometry file, not a printer-specific project or sliced toolpath. Color-to-filament assignment depends on the slicer.
- `output/base.stl`, `output/markings.stl`, `output/wheel_stops.stl`: aligned parts for assigning separate filaments.
- `parking_6.scad`: editable, parametric OpenSCAD source.
- `output/parking_6_preview.png`: preview of the exported geometry.
- `output/validation.json`: mesh validation results.

色分け用の3つのSTLは、**ひとつのオブジェクトの複数パーツとして同時に読み込み、元の座標を保持**してください。枠線と車止めの底面はZ=3 mmです。それぞれを自動でベッド面へ落とすと位置が崩れます。土台は濃いグレー、枠線は白、車止めは黄色の想定です。単色プリントの場合は一体STLを使い、凸部分を塗装できます。

## Printing / 印刷

Place the large flat base on the bed. The geometry has no unsupported overhangs requiring support. A 0.4 mm nozzle and 0.2 mm layers are reasonable starting settings; review the sliced result for your printer and material.

必要な造形範囲は少なくとも216 × 128 mmです。220 mm幅のベッドでは左右に2 mmずつしか余裕がないため、ブリムやスカートを含めて収まるか確認してください。実機用の温度・速度・充填率は設定していません。

## Rebuild and validation / 再生成・検証

With OpenSCAD installed, run `python3 build.py`. To also render the preview, run `python3 build.py --preview` in a Python environment with Pillow and NumPy. The build script falls back to the x86_64 OpenSCAD executable on macOS if its native Qt build reports the NEON startup error.

Edit the parameters near the top of `parking_6.scad` to change the design. The validation script intentionally checks this delivered six-bay, 216 × 128 × 6 mm configuration; update its expected values if you change those dimensions.

検証では、一体STLが閉じた単一の連結メッシュであること、面の向き、外形寸法、分割パーツとの体積整合、6個の独立した車止め、3MFの単位と色データを確認しています。**実車との適合、スライサーによる確認、試し印刷は未実施です。**
