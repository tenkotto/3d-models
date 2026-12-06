# 日本の交差点と横断歩道 · 1:64

![完成メッシュを上から見た組立図](preview.png)

## 印刷する部品

| 作るもの | parts 内の3MFと個数 | 設置寸法 |
|---|---|---|
| 横断歩道が四面にある十字路 | centre ×1、approach ×4 | 接続面間320 × 320 mm、ツメを含む最大351 × 351 mm |
| 直線の横断歩道 | straight_crosswalk ×1 | 接続ピッチ160 mm、外寸191 × 136 × 4.4 mm |
| 横断歩道のない小型十字路 | compact_cross ×1 | 接続ピッチ160 mm、外寸191 × 191 × 4 mm |

Each STL is an alternative to the 3MF of the same name. Print at 100%, flat as supplied. The largest unrotated bounding dimension of any individual part is 191 mm. Keep the compact junction square to the bed axes on a 220 mm bed. The assembly shown on the left uses four existing straights for context.

中央板の四辺に、同じ進入路を90度ずつ回し、内側の小さいツメ2個を上からはめます。片側0.25 mmの逃げを設けています。外側の従来型ジョイントに手持ちの道路を接続してください。通常の十字路と直線横断歩道は1枚で使えます。

The four-crossing footprint corresponds to one old 160 mm intersection with an 80 mm half-straight on each of its four sides. Allow 80 mm extra on every approach when replacing the old intersection on its own. The mid-block tile needs an extra 12 mm of scenery clearance on each side for the landings. Other road tiles can be reused. The new road surface replaces the old raised bars. A paint-only change would leave the original ridges across the lanes.

## 実例と模型寸法

The street layout takes its four crossings from the published plan for 市民館前交差点 in Chino. The on-site photographs and plan for 東港線十字路 in Niigata show the relation between street corners, zebra bars and approaching traffic. The model uses the conventional 45 cm spacing and two lanes, with seven bars across each carriageway. The current Chino example uses wider gaps and an escort zone. Buildings, signal equipment and site-specific traffic islands are outside the road model. [長野県警・市民館前の実例](https://www.pref.nagano.lg.jp/police/anshin/koutsu/oudanhodou-hakusenkankaku.html) · [国交省・東港線十字路の現地写真、PDF 29枚目](https://www.hrr.mlit.go.jp/niikoku/jikozero/pdf/04_shiryou.pdf#page=29)

| Feature | 模型 | 1:64換算 | Basis |
|---|---:|---:|---|
| 車両の進行方向に測る横断歩道の幅 | 62.5 mm | 4.00 m | 警察庁の原則4 m以上に合わせた |
| 白線の太さ／白線間の空き | 7.03125 / 7.03125 mm | 45 / 45 cm | 国内の従来型の配列 |
| 横断帯と停止線の端の間隔 | 16 mm | 1.024 m | 警察庁の原則1〜5 mの範囲 |
| 縁石間の片側1車線 | 47.5 mm | 3.04 m | 既存2車線道路との接続に合わせた寸法 |
| 横断口の歩道奥行き | 20.5 mm | 1.31 m | 既存道路からの張り出しを抑えた模型上の寸法 |

The stop lines run across the incoming left-hand lanes. The raised paint is 0.2 mm high for a one-layer relief. Each curb cut ends in a 0.2 mm lip. The 4.69 mm tactile paver pitch represents a 30 cm module. The reduced dot count and 1.05 mm dot diameter allow the relief to print on a 0.4 mm nozzle. Paint the zebra bars and stop lines white, the sidewalks concrete grey, and the two rows of warning blocks yellow. The 3MF contains a single printable solid per file. [警察庁・交通規制基準 第6](https://www.npa.go.jp/laws/notification/koutuu/kisei/kisei20260316-2.pdf#page=83) · [福島県・白線と間隔](https://www.pref.fukushima.lg.jp/sec/01010d/tenji320.html) · [浜松市・横断歩道手前の点状ブロック](https://www.city.hamamatsu.shizuoka.jp/dourokikaku/traffic/douro_ud/29.html)

## 検証

- Final STL and millimetre 3MF files were exported for all four parts. Each STL passed the single-shell, closed-edge, winding and bed-contact checks. A 0.5 mm underside scan found zero recessed area. The final 3MF files were each sliced in Bambu Studio for an assumed A1, Generic PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls and 10% gyroid. Support and brim were off. The slicer reported zero per-plate warnings and generated zero support paths. The four-crossing assembly is estimated at about 160 g.
- The four-way assembly and existing straight connectors passed solid-intersection checks at their intended locations. The curb sweeps for straight, left-turn and right-turn paths passed for a 75 × 32 mm rectangular vehicle at 0.2 mm plan resolution. This uses an assumed car envelope. It is not a measurement of the user's car.
- 実際の印刷、既存部品とのはめ具合、車輪の転がり、反り、繰り返し着脱でのツメの強度は未確認です。組立試験は中央板1枚と進入路1枚から始められます。
- 検証結果は validation.json、layout_checks.json、slicing.json にあります。

## Editable CAD

Open source/junction.scad in OpenSCAD with both flat-road source meshes alongside it. The default view shows the assembled four-crossing intersection. Set part to centre, approach, straight_crosswalk or compact_cross and render to export the corresponding single part. Use the files in parts for printing. The flat meshes in source supply the legacy connector geometry.
