# コンビニと道路工事のある街

![組み上がり](town_preview.png)

中央通りをはさんで、北にコンビニと駐車場、南に工事区画を置いた1/64の街です。The two loops share Main Street. A car can leave the store, climb the gentle hill behind it, cross Main Street at the east junction and return past the roadworks. The east S-bend and west crossing are open ends for extending the town.

| 配置 | 必要な平面寸法 | 道路数 |
|---|---:|---:|
| プレビューの街全体 | 1,386.53 × 912 mm | 28 |
| 西の横断歩道 Z と東の L15・R15 を外した場合 | 911 × 912 mm | 25 |

Dimensions include the connector tabs. The store sets the 67 mm overall height. Quantities describe the layout. 印刷済みの在庫数は仮定していません。

## 並べ方

1. [上面の組立図](assembly_map.png)を開き、左に小型十字路 X、右に大交差点の中央板 J を置きます。中心間は640 mm。中央板 J の四辺へ A を1枚ずつ内向きにはめます。
2. From X, build Main Street eastward using ST → ST → H. Join it to the west approach of J. The four crossings face their incoming lanes.
3. 北回りの奥の横一列は ST → G → ST、南回りの手前の横一列は ST → R → ST です。組立図の C を四隅に置き、各列を西・東の縦道につなぎます。最後のタイルは両端のツメを合わせて上から置きます。
4. Add Z at the west end. Starting at the east approach, join L15 then R15. The road straightens out again about 41.54 mm north of Main Street.
5. 駐車場の入口を中央通りの北縁にそろえ、車止めの奥に店舗を置きます。X の中心を (0, 0)、東を +X、北を +Y としたとき、駐車場の左手前は (156, 56) mm、店舗は (156, 184) mm。駐車場と道路は横に並べる方式で、路面2.4 mmと入口先端0.2 mmの間に2.2 mmの段差があります。
6. Place the roadworks panel inside the southern block with its lift-off plate facing the front of the layout. The panel and loose props sit on the table. Cars on the southern loop can continue past it while the plate is out. The open trench is accessible from above.

## 使用した既存パーツ

The assembled [3MF](town_VIEW_ONLY.3mf) is a viewing file. Use the individual files below at 100% for any pieces you need. 地図の淡緑と薄茶は街区を区別するための図の背景色です。

| 地図の記号 | 印刷用ファイル | 数 |
|---|---|---:|
| ST | [直線](../tomica-road-flat-bottom-v1/parts/v5/straight.3mf) | 10 |
| H | [ハーフ直線](../tomica-road-flat-bottom-v1/parts/v5/straight_half.3mf) | 3 |
| C | [90°カーブ](../tomica-road-flat-bottom-v1/parts/v5/curve.3mf) | 4 |
| G | [ゆるい丘](../tomica-road-flat-bottom-v1/parts/terrain/gentle_hill.3mf) | 1 |
| R | [小さな起伏](../tomica-road-flat-bottom-v1/parts/terrain/rolling_road.3mf) | 1 |
| X | [小型十字路](../tomica-road-junction-jp-v2/parts/compact_cross.3mf) | 1 |
| Z | [直線横断歩道](../tomica-road-junction-jp-v2/parts/straight_crosswalk.3mf) | 1 |
| J | [大交差点の中央板](../tomica-road-junction-jp-v2/parts/centre.3mf) | 1 |
| A | [横断歩道付き進入路](../tomica-road-junction-jp-v2/parts/approach.3mf) | 4 |
| L15 / R15 | [左15°](../tomica-road-flat-bottom-v1/parts/flow/bend_left_15.3mf)・[右15°](../tomica-road-flat-bottom-v1/parts/flow/bend_right_15.3mf) | 各1 |

| 街区内の模型 | 印刷用ファイルと数 |
|---|---|
| Store | [店舗キット](../convenience_store/flat_kit/README.md) 1棟。標準部品は[プレート01〜08](../convenience_store/flat_kit/plates/)を各1組 |
| Six-bay parking | [左半分](../parking_300/parts/parking_left.stl)・[右半分](../parking_300/parts/parking_right.stl) 各1、[連結キー](../parking_300/parts/parking_joiner.stl) 2 |
| Roadworks | [工事道路](../construction-lift-off-road-v1/parts/road_base.stl) 1、[外せる鉄板](../construction-lift-off-road-v1/parts/road_plate_reuse.stl) 1 |
| Site perimeter | [コーン](../construction-zone-kit-jp-v2/parts/cone.stl) 5、[バリケード](../construction-zone-kit-jp-v2/parts/barrier.stl) 3 |

## 寸法と確認範囲

| 対象 | 模型 | 1/64の実寸換算 | 配置上の意味 |
|---|---:|---:|---|
| 標準道路の全幅 | 112 mm | 7.17 m | 既存の2車線道路に合わせた |
| 直線の白線間の片側有効幅 | 43.5 mm | 2.78 m | 想定車幅35 mmに計8.5 mmの余裕 |
| 90°カーブの中心半径 | 80 mm | 5.12 m | 遊び用の急カーブ。長い車は中央線をまたぐ可能性あり |
| 駐車枠の有効幅 | 40.8 mm | 2.61 m | 想定車幅35 mmに計5.8 mmの余裕 |

The source and exported meshes were checked at their existing scale. The route graph has 29 matched joints and two independent loops. Four longitudinal wheel tracks were sampled across each joint, at lateral offsets of ±11 and ±35 mm and 0.5 mm travel intervals over 32 mm. Every sampled point had a road surface. The largest computed solid intersection between neighboring road meshes was 0.0000711 mm³ at the S-bend. [配置座標と部品数](placement.json) · [道路ペアの干渉体積](mesh_fit.json)

Both images were rendered from the delivered 3MF. The roof and loose plate are reachable from above. 実際の手の届きやすさは置く台と遊ぶ向きで変わります。全体を組んだ状態でのスライス、印刷、はめ合い、車両走行、耐久試験は行っていません。特に店舗前の段差と四隅の内側車線は、手持ちの車での確認箇所です。
