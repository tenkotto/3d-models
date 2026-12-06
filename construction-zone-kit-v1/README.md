# Construction Zone Kit v1 / トミカ工事現場セット

Canonical revision: `construction-zone-kit-v1`. Ready for a **test print**; physical fit and child-play durability have not been tested.

保存先: `./construction-zone-kit-v1/`

Use the numbered files in `plates/`, or the individual STLs in `parts/`. Units are **millimetres**; import at **100%**. The plates contain geometry only, not printer settings or G-code. Open each plate as a separate project. Colours in the previews show a possible paint scheme and are not automatic multicolour print instructions.

## Efficient modelling and printing order / 効率的な順序

| Stage | Model / file | Why this comes first |
|---|---|---|
| 0 | Shared foot + stem + cone + two barriers / `00_fit_trial.3mf` | Validate the common joint and barrier link with a small batch. |
| 1 | 8 cones + 14 feet / `01_cones_and_feet.3mf` | 共通台座を先に確定。小物だけでも道路工事遊びを始められます。 |
| 2 | 4 barriers + 4 signs + 2 signals / `02_barriers_and_signs.3mf` | All use the same 4 × 3 mm stem; only the visible panel changes. |
| 3 | Road plate + generator / `03_equipment.3mf` | Add work-area scenery after the traffic-control pieces work. |
| 4 | Storage tray / `04_storage.3mf` | 部品数・収納寸法が固まってから、最も大きい部品を印刷します。 |

The CAD for every stage is already included. This order is for efficient physical trials and batch printing, not a list of unfinished models.

最初に `00_fit_trial.3mf` を印刷してください。先頭の台座は左から **tight / standard / standard / loose**。同梱の試験用支柱、バリケードの脚で差し込みを確認します。4つの台座で2枚のバリケードを立て、横から連結してみてください。合わない場合は一括縮小せず、`optional/foot_tight.stl` または `foot_loose.stl` を選びます。

Trial parts are extra. Plates 01–04 alone contain the complete set; reuse successful trial parts by deleting the corresponding copies before slicing. If the standard foot is unsuitable, replace all 14 feet on plate 01 with the chosen variant before printing.

## Included print parts / 部品一覧

Sizes below are in the supplied **print orientation**, not the assembled orientation.

| STL in `parts/` | Count | X × Y × Z mm |
|---|---:|---:|
| `cone.stl` | 8 | 10 × 10 × 14 |
| `foot.stl` | 14 | 10 × 14 × 4 |
| `barrier.stl` | 4 | 32 × 16 × 3.6 |
| `reversible_sign.stl` | 2 | 26 × 36 × 3.6 |
| `arrow_left.stl` | 1 | 26 × 36 × 3.6 |
| `arrow_right.stl` | 1 | 26 × 36 × 3.6 |
| `signal_stop.stl` | 1 | 14 × 42 × 4 |
| `signal_go.stl` | 1 | 14 × 42 × 4 |
| `road_plate.stl` | 1 | 50 × 36 × 1.6 |
| `generator.stl` | 1 | 26 × 16 × 18 |
| `storage_tray.stl` | 1 | 160 × 116 × 30 |

Total: 35 pieces, including 14 feet and one storage tray. There are 14 STL designs including the three optional fit-test designs. The tray has six open cells; a checked bounding-box packing arrangement holds all 34 loose parts with one cell spare. See `output/storage_preview.png`. Panels must be removed from their feet for storage. Real stacking stability is untested.

## Assembly and play / 組み立てと遊び方

1. Print every part in the supplied orientation. Panels lie flat, relief side up. Stand them up only after printing.
2. 差し込み寸法は支柱4 × 3 mm、標準穴4.4 × 3.4 mm。片側0.2 mmの隙間、差し込み深さ3 mm、穴底1 mmです。看板4枚と信号2本に台座各1個、バリケード4枚に各2個を使います。接着せず、着脱して使う設計です。
3. Slide the tongue on the right of one barrier into the slot on the left of the next. The intended spacing is 28.2 mm between panel origins, with 3.8 mm tongue engagement and 2.2 mm between neighbouring feet. This is a loose locating joint, not a snap lock or a handle for lifting the entire line.
4. 通行止め看板の表には立体記号、裏は平面があります。`output/detour_labels.svg` を100%で印刷し、50 mmの検尺線を確認してから、24 × 16 mmの「DETOUR」ラベルを裏面に貼ります。方向転換は台座から抜き、180°回して差し直します。
5. Paint the signal's top raised lamp red on `signal_stop`, and the bottom raised lamp green on `signal_go`; paint inactive lamps dark. Signals are non-electronic and have no moving light selector. Swap the two complete signals between approaches to change traffic priority.
6. 道路覆工板は地面や道路面に置く薄いプレートです。端0.4 mm、中央1.6 mm、斜面5 mm。穴の上に渡す荷重用の橋ではありません。実車玩具の車輪・バンパー・底面が引っかからないか確認して使います。

The kit is freestanding and requires no changes to existing road or parking parts. Existing road references: 160 mm connection pitch and 112 mm overall straight-piece width, checked against the local v5 files. These dimensions are not a guarantee of clear drivable width.

車を通す部分は、小物の台座や看板の張り出しも含めて**45 mm以上の連続した空間**を確保する想定です。幅35 mm以下の車なら左右5 mmずつの余裕になりますが、これは仮定値です。大きい車・トラック・カーブでは実物に合わせて配置を広げてください。固定された車線・旋回路はこのセットに含みません。

## Print assumptions / 印刷条件

- Starting point: PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15–20% infill. This is a suggested starting profile, not a tested printer profile.
- Every part has a flat contact at Z=0. Panels are 3 mm thick, raised symbols 0.6 mm; stems are 4 × 3 mm, tray walls 2 mm and floor 2.4 mm. Feet have a 1 mm floor.
- サポート不要を意図した分割です。看板・バリケードを立てた向きで印刷しないでください。発電機の浅い横溝には最大1.2 mmの短い天井があるため、スライスプレビューで確認してください。
- Five plates are geometrically checked against an **assumed 180 × 180 mm bed**, with at least 5 mm object spacing and 5 mm edge margin. Your printer model was not established in this turn; select the actual printer and verify its usable area before slicing. Brims and printer exclusion zones are not included in these bounds.
- 象足で差し込み脚が太くなることがあります。まず試験プレートで確認。台座の穴は入口を広げてありますが、無理に押し込まないでください。
- A colour change above Z=3 mm can colour the flat panels' raised details, but the STOP/GO lamps still need selective painting. Single-colour prints remain usable. White cone bands can be painted; there are no separate small band pieces.

小さな部品を含みます。口に入れる年齢の子向けの安全性は確認していません。看板の転倒しにくさ、差し込みの保持力、破損時の形状も実物で確認が必要です。

## Scale audit / スケール確認

These are sturdy play accessories inspired by 1/64 scenery, with intentional enlargement. They are not exact replicas. The audit reduced the first barrier design from 40 × 24 mm assembled to 32 × 17 mm including its tongue, bringing it closer to the cone height.

| Feature | Model mm | Implied at 1/64 | Real example / status |
|---|---:|---:|---|
| Cone height | 14 | 0.896 m | 0.700 m example; +28%, deliberately enlarged |
| Cone base width | 10 | 0.640 m | 0.380 m example; +68%, wider base for handling |
| Barrier panel width, excluding tongue | 28 | 1.792 m | 1.200 m example; +49%, deliberately enlarged |
| Barrier assembled height | 17 | 1.088 m | 0.800 m example; +36%, deliberately enlarged |
| Sign panel | 26 × 18 | 1.664 × 1.152 m | No matched real product; uncertain scale |
| Signal assembled height | 43 | 2.752 m | No matched real product; uncertain scale |

寸法比較の資料: [トーグ安全工業 ダイジェストカタログ](https://www.tougu.co.jp/files/digest_catalogue_2023.pdf)。コーン700 mm・底幅380 mm、バリケード幅1200 mm・高さ800 mmの製品例を比較対象にしています。収納箱は実物建造物の縮尺模型ではなく、模型部品を収納する道具です。

## Verification and file roles / 検証範囲

- CAD and exported STL: all 14 designs have finite vertices, nonzero triangle areas, closed edges, consistent winding, one connected shell, positive volume, expected dimensions and contact at Z=0.
- 3MF: millimetre units, object counts, round-trip bounds and ZIP integrity checked. Plates 01–04 have exactly the required quantities. Plate 00 is optional.
- Bambu Studio: geometry import checked for all 43 object instances across the five plates; every instance reported `manifold = yes`. This does **not** mean G-code was generated or toolpaths reviewed.
- スライサーのプリンター設定・ツールパス、実印刷、はめ合い、安定性、車輪通過、子どもの使用テストは未確認です。判定は **試し刷り可能 / Ready for test print** です。

`output/kit_preview.png`, `assembly_detail.png`, `storage_preview.png` and `print_layout.png` are rendered from the final exported meshes. `assembly_VIEW_ONLY.3mf` and `storage_VIEW_ONLY.3mf` are viewing files: **do not print them as assembled scenes**. `plates/*.3mf` and `parts/*.stl` are the print inputs. `validation.json`, `bill_of_materials.csv` and `bambu_import_check.txt` contain the numeric checks. The archive `output/construction_zone_kit_v1.zip` contains this revision, source, tools, all parts, plates and previews.

## Rebuild

Requires OpenSCAD, Python 3, NumPy and Pillow. Run `python3 build.py` from this folder. On macOS the script falls back to the Intel OpenSCAD executable through Rosetta if the native version probe fails. Set the `OPENSCAD` environment variable only if using a different executable. Existing road and parking folders are not dependencies of this build.

モデリングを拡張する際も、共通台座→新しい看板面→追加の現場小物→最後に収納箱の順序を保つと、変更箇所と試し刷りを最小限にできます。
