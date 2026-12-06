# コンビニと道路工事のある街

[模型一覧に戻る](../README.md)

![組み上がり](town_preview.png)

中央通りをはさんで、北にコンビニと駐車場、南に工事区画を置いた1/64の街です。2つの周回路が中央通りを共有しています。店舗を出て裏の丘を上り、東の交差点で中央通りを横切り、工事現場の前を通って戻る配置です。東のS字と西の横断歩道の先は、街を延長するために開けています。

| 配置 | 必要な平面寸法 | 道路数 |
|---|---:|---:|
| プレビューの街全体 | 1,386.53 × 912 mm | 28 |
| 西の横断歩道 Z と東の L15・R15 を外した場合 | 911 × 912 mm | 25 |

外寸は接続ツメを含みます。高さは店舗の67 mmです。数量は配置に必要な数を表しています。 印刷済みの在庫数は仮定していません。

## 並べ方

1. [上面の組立図](assembly_map.png)を開き、左に小型十字路 X、右に大交差点の中央板 J を置きます。中心間は640 mm。中央板 J の四辺へ A を1枚ずつ内向きにはめます。
2. Xから東へST → ST → Hを並べ、Jの西側進入路につなぎます。4方向の横断歩道はそれぞれの進入車線へ向けます。
3. 北回りの奥の横一列は ST → G → ST、南回りの手前の横一列は ST → R → ST です。組立図の C を四隅に置き、各列を西・東の縦道につなぎます。最後のタイルは両端のツメを合わせて上から置きます。
4. 西端にZを付けます。東の進入路からL15、R15の順につなぐと、中央通りから約41.54 mm北へずれて平行な道路に戻ります。
5. 駐車場の入口を中央通りの北縁にそろえ、車止めの奥に店舗を置きます。X の中心を (0, 0)、東を +X、北を +Y としたとき、駐車場の左手前は (156, 56) mm、店舗は (156, 184) mm。駐車場と道路は横に並べる方式で、路面2.4 mmと入口先端0.2 mmの間に2.2 mmの段差があります。
6. 工事道路は南街区の内側に、鉄板を外す部分が手前へ向くよう置きます。道路と小物は台へ直接置きます。鉄板を外しても南の周回路を通れ、開いた穴には上から手が届きます。

## 使用した既存パーツ

組み立て済みの[3MF](town_VIEW_ONLY.3mf)で配置を確認できます。印刷には下の個別ファイルを100%で使い、必要な分だけ追加してください。 地図の淡緑と薄茶は街区を区別するための図の背景色です。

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
| 店舗 | [店舗キット](../convenience_store/flat_kit/README.md) 1棟。標準部品は[プレート01〜08](../convenience_store/flat_kit/plates/)を各1組 |
| 6台用駐車場 | [左半分](../parking_300/parts/parking_left.stl)・[右半分](../parking_300/parts/parking_right.stl) 各1、[連結キー](../parking_300/parts/parking_joiner.stl) 2 |
| 工事道路 | [工事道路](../construction-lift-off-road-v1/parts/road_base.stl) 1、[外せる鉄板](../construction-lift-off-road-v1/parts/road_plate_reuse.stl) 1 |
| 工事区画の囲い | [コーン](../construction-zone-kit-jp-v2/parts/cone.stl) 5、[バリケード](../construction-zone-kit-jp-v2/parts/barrier.stl) 3 |

## 寸法と確認範囲

| 対象 | 模型 | 1/64の実寸換算 | 配置上の意味 |
|---|---:|---:|---|
| 標準道路の全幅 | 112 mm | 7.17 m | 既存の2車線道路に合わせた |
| 直線の白線間の片側有効幅 | 43.5 mm | 2.78 m | 想定車幅35 mmに計8.5 mmの余裕 |
| 90°カーブの中心半径 | 80 mm | 5.12 m | 遊び用の急カーブ。長い車は中央線をまたぐ可能性あり |
| 駐車枠の有効幅 | 40.8 mm | 2.61 m | 想定車幅35 mmに計5.8 mmの余裕 |

ソースと出力メッシュを元の縮尺で検査しました。接続図では29か所の継ぎ目と独立した2周回路を確認しています。各継ぎ目で、中心から左右±11 mm・±35 mmの4本の車輪位置を、32 mmの区間で0.5 mmずつ調べ、全検査点に路面がありました。隣接道路の立体干渉の最大値はS字部分の0.0000711 mm³でした。 [配置座標と部品数](placement.json) · [道路ペアの干渉体積](mesh_fit.json)

2枚の画像は配布3MFから描画しています。屋根と取り外す鉄板は上から触れる配置です。 実際の手の届きやすさは置く台と遊ぶ向きで変わります。全体を組んだ状態でのスライス、印刷、はめ合い、車両走行、耐久試験は行っていません。特に店舗前の段差と四隅の内側車線は、手持ちの車での確認箇所です。
