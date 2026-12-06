# T字路と2分割の90°カーブ

![印刷用メッシュから作った組立上面図](preview.png)

| 印刷用3MF | 必要数 | 1枚の外寸 (mm) | PLA目安／枚 |
|---|---:|---:|---:|
| [T字路](parts/t_junction.3mf) | 1 | 191 × 151.5 × 4 | 50.0 g |
| [45°カーブ](parts/curve_45.3mf) | 2 | 169.3 × 142.5 × 2.8 | 31.8 g |

Print each tile flat at 100%. The matching STL files provide the same geometry. The 3MF files contain a single solid each. White paint on the raised markings and grey on the T-junction sidewalks reproduce the preview.

## 組み立て

1. T字路は3方向に既存の道路をつなげます。枝道から本線へ出る左側車線に停止線があります。突き当たり側は歩道です。
2. Place both curve pieces face up. Turn the second piece 45° on the table to continue the bend, align both tabs with the opposite sockets and lower it into place. The other ends accept existing road tiles.
3. 入口から進行方向に160 mm、その直角方向に160 mm進んだ地点が出口の中心です。ツメまで含むカーブ2枚の外寸は231.5 × 231.5 mm。旧1枚カーブより両軸とも80 mm広く場所を取ります。

## Scale and compatibility

| Feature | Model | At 1:64 | Basis |
|---|---:|---:|---|
| Road width at connections | 112 mm | 7.17 m | Existing two-lane tiles |
| T-junction lane, centre to curb | 47.5 mm | 3.04 m | Existing compact Japanese junction |
| Through-road connection pitch | 160 mm | 10.24 m | Existing straight |
| Radius of each curved section, road centre | 111.72 mm | 7.15 m | Tight model-town corner with 20 mm tangents for the joints |

三方向の配置は福島市の実在する丁字交差点を参考にし、枝道側に停止線のある住宅街向けの形に簡略化しました。カーブは手持ちのタイルの接続ピッチから半径を決めました。[国土交通省・西道路入口交差点](https://www.thr.mlit.go.jp/Bumon/J77101/homepage/fukushima_jikozero/route13/f36.html) · [警察庁・交通規制基準「一時停止」](https://www.npa.go.jp/laws/notification/koutuu/kisei/kisei20240301_1.pdf#page=152)

## Verification

- The editable OpenSCAD uses the flat-bottom kit's road meshes for the original connectors. Both final STL files are closed, single-shell solids. The 3MF unit is millimetres. The 0.5 mm underside scan found zero recessed footprint in either tile. Small numerical slivers on elevated downward faces total under 0.002 mm² per tile.
- 各接続面に既存の直線を置き、45°同士およびT字路と45°の接続も完成STLで確認しました。計算上の最大重複体積は0.000019 mm³です。
- A swept 75 × 32 mm rectangle cleared the curbs on all six legal T-junction movements. Through both curve lanes the swept bodies cleared the painted lines and each other, checked on a 0.2 mm grid. The test models a hand-guided car and assumes those dimensions.
- 参考機種をBambu A1とし、Generic PLA、ノズル0.4 mm、積層0.2 mm、壁3周、インフィル10%のジャイロイドで最終3MFを個別スライスしました。ブリム・サポートをオフにして両方ともプレート警告0件、サポート経路0本です。全3枚の合計目安は約114 gです。
- Ready for a test print. Actual connector fit, wheel travel, warping and repeated handling still need a physical trial.

To edit geometry, open source/roads.scad beside its two reference meshes. Select t_junction or curve_45 in the part selector to export one printable tile. The default assembly is a viewing layout. The numerical results are in mesh_checks.json, layout_checks.json and slicing.json. The Python rebuild and validation scripts use the sibling flat-bottom and junction projects in the original workspace.
