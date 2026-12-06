# トミカ用高架道路 v3 · Open-frame overpass

完成時の上側道路は **1,791 × 112 × 96.4 mm**。v2の坂の曲線、路面、車線、地上の接続、中央橋を引き継ぎ、2〜5段目の土台を路面パネルと左右の筋交い入りフレームに分けました。模型として試し刷りできる段階です。

![完成状態](output/overview.png)

## 使用量と印刷部品

Bambu Studio 02.09.01.70、A1、0.4 mmノズル、Generic PLA、テクスチャードPEIを想定した単色・1部品ずつのスライス見積もりです。同一部品の v2 記録は STL ハッシュを照合して再利用しました。既存の下道、塗装、試し刷り、失敗分は集計外です。

| 片側の区間 | v2 | v3 | parts/ 内の印刷用STLと、両側を作る数量 |
|---|---:|---:|---|
| 1段目 | 63.9 g | 63.9 g | ramp_1 × 2 |
| 2段目 | 119.2 g | 75.2 g | panel_2 × 2、frame_2 × 4 |
| 3段目 | 160.7 g | 80.6 g | panel_3 × 2、frame_3 × 4 |
| 4段目 | 213.5 g | 88.8 g | panel_4 × 2、frame_4 × 4 |
| 5段目（橋台付き） | 230.7 g | 106.2 g | panel_5 × 2、frame_5 × 4 |
| 中央橋・1枚 | 73.2 g | 73.2 g | bridge_deck × 1 |
| **全体** | **1,649.1 g / 51.9 h** | **902.5 g / 30.1 h** | **10種類・27部品** |

**印刷済み区間の刷り直しは不要です。** v2の完成済みの坂は番号ごとそのまま使えます。未印刷の区間だけv3の同番号のパネルとフレーム2個にします。1段目と中央橋のSTLはv2と同一です。下道は既存の v5 直線を使います。

## Slicer settings

Use the supplied STL orientations at 100% scale. Center each item on the plate. Layer height 0.20 mm, 3 walls, 5 top layers (minimum 1 mm), 3 bottom layers, gyroid infill, brim off. Set infill to 5% for each new panel and frame, 10% for ramp_1, and 15% for bridge_deck. **Only ramp_1 uses support** (normal auto, snug, build plate only) for its inherited 1.2 mm underside recess. Remove that support before joining the ground road. All eight new part types sliced with supports off and an empty plate-warning field.

Panels print with their inclined underside rotated onto the bed. Each panel has four small underside key sockets measuring 9.6 × 4.6 mm in plan; check their bridged roofs after printing. Frames print on their broad side. The bridge has four inherited underside sockets. The largest new panel footprint is 193.75 × 112 mm. All files fit individually on an assumed 220 × 220 mm usable bed with 5 mm edge allowance. Paint the raised markings after printing if desired.

## 組み立て

1. まず一番高い5段目を片側だけ試せます。panel_5 を1枚、frame_5 を2個（合計約106 g）。フレームを立て、背の高い橋受けの柱を2本とも橋の方向に向けます。
2. 左右のフレームを100 mmピッチに置き、パネルを上から載せます。各フレームの突起2個がパネル裏の穴に入り、路面の両端をフレーム上面で支えます。接着不要。各穴の設計クリアランスは水平片側0.3 mm、上側0.3 mm。足のがたつき、路面中央のたわみ、突起の抜き差しを確認してください。
3. 2〜4段目も同じ番号のフレーム2個とパネル1枚で組みます。地面側から 1 → 2 → 3 → 4 → 5 の順に既存形状の継手を合わせ、反対側は同じ組をテーブル面内で180°回して配置します。
4. 既存の下道を中央に通し、中央橋を上から4か所の受け座へ載せます。位置決め突起が入り、4点すべてで着座することを確認。中央橋は上に外せます。高い区間はパネルとフレームが別体なので、移動する時は下から支えてください。

![中央橋と脚の拡大](output/bridge.png)

## 寸法・検証

| 寸法 | 模型 | 1/64換算 | 比較と判断 |
|---|---:|---:|---|
| 道幅 | 112 mm | 7.17 m | v5道路と同幅。v2が参考にした飯田市・市道伊賀良505号橋の幅5.2 mより広い遊び用の設計 |
| 片車線の白線間 | 43.5 mm | 2.78 m | 幅35 mmの想定車に左右各4.25 mm |
| 下道路面から橋裏 | 72 mm | 4.61 m | 高さ55 mmの想定車に17 mm。白線上でのクリアランスは71.6 mm |
| 中央橋の継ぎ目間 | 160 mm | 10.24 m | v2の参考橋17.2 mを玩具用に短縮 |
| 片側の坂の長さ | 800 mm | 51.2 m | v2と同じ。最大勾配15.56% |

Upper-route footprint is approximately 0.201 m², excluding the crossroad. The pier frames are a new toy-scale structure. The original bridge reference informed the road-over-road layout. The panel is at least approximately 3.5 mm thick outside the key sockets; the side supports leave a roughly 92 mm transverse span between upper chords. The center bridge seats on four 12.4 × 12 mm pads.

Every printable STL passed single-shell closure, edge orientation, volume, bed-contact and bounding-box checks. Intersections were checked for new and mixed v2/v3 ramp joints, frame seats, five bridge lift positions and the 129 mm-wide crossing corridor. Exported wheel tracks were sampled every 0.2 mm. The ideal 70 × 35 mm car with 40 mm wheelbase and 2 mm ground clearance retained about 1.68 mm minimum clearance in both lanes. Physical print, joint fit, deck deflection, frame strength and rolling performance remain untested.

**Files.** Print the STLs in `parts/`. The two PNGs in `output/` show assembled print meshes; JSON files contain per-part weights, dimensions and numerical checks. `model.scad` is the editable panel/frame source. Keep `source/` beside it for its original v2 input meshes. Set stage to 2–5, piece to "panel" or "frame", and print_pose to true before exporting. The geometry uses millimeters.
