# Interactive flat-print store kit / 屋根着脱・スライドドア版

This revision adds a **lift-off roof cap** and a **manually operated two-leaf sliding entrance** while preserving the 300 × 202 mm store footprint and flat-print construction. The two 18 mm door leaves each travel 18 mm outward, opening the full 36 mm entrance. The roof remains removable and is located by eight shallow strips glued to its underside.

入口ドアは手で左右へ動かすギミックです。自動開閉用のモーターやばねは含みません。屋根は壁へ接着せず、内側の位置決めストリップを壁内へ差し込む「被せる方式」です。

## Key dimensions / 主な寸法

| Item / 項目 | Dimension / 寸法 |
| --- | --- |
| Assembled store / 店舗全体 | 300 × 202 × 67 mm |
| Largest print part / 最大印刷パーツ | 150 × 101 × 5 mm |
| Door opening / 入口開口 | 36 mm |
| Door leaves / 引き戸 | 18 mm wide × 27.5 mm high, 2 copies |
| Travel / 移動量 | 18 mm per leaf |
| Track channel / レール溝 | 1.3 mm |
| Printed frame + clear insert / 枠＋透明板 | 0.8 mm nominal |
| Nominal track clearance / レール片側隙間 | 0.25 mm |
| Roof locator clearance / 屋根リップ隙間 | 0.35 mm per wall side |
| Loose floor/roof keys / 床・屋根キー | 12 × 6 mm; 0.2 mm nominal edge clearance |
| Wall insertion tabs / 壁タブ | 8 × 1.6 × 2 mm; 0.2 mm nominal clearance |
| Generic print layouts / 配置済みプレート | 8 plates for 180 × 180 mm beds |

All geometry is already at model size. Import at **100%, in millimeters**; do not scale by 1/64 again. The 3MF plates are generic geometry layouts rather than printer-specific projects or G-code.

## Added feature parts / 追加パーツ

| ID | Part / 内容 | Copies | Print size, mm |
| --- | --- | ---: | --- |
| F1 | Lower sliding track / 下レール | 1 | 73 × 1.7 × 1.6 |
| F2 | Upper sliding track / 上レール | 1 | 73 × 1.7 × 1.6 |
| F3 | Sliding door frame / 引き戸枠 | **2** | 27.5 × 18 × 0.6 |
| G4 | Optional clear insert / 引き戸透明板 | **2** | 25.1 × 15.6 × 0.2 |
| K1 | Floor seam key / 床接続キー | **8** | 12 × 6 × 1 |
| K2 | Roof seam key / 屋根接続キー | **8** | 12 × 6 × 0.8 |
| R1–R4 | Front/rear roof locator strips / 屋根前後リップ | 1 each | 141.25 × 5 × 1.2 |
| R5–R8 | Side roof locator strips / 屋根左右リップ | 1 each | 80.25 × 5 × 1.2 |

The wall and storefront tabs are integrated into B1–B5 and C1–C3; no separate wall-tab STL is required. There are 36 unique STL files. Repeated keys, doors and rails are already duplicated on the print plates.

透明板にはG4を透明材料で造形するか、`templates/door_glazing_template_A4.svg`を100%で印刷し、0.2 mm程度の透明PET板を2枚切り出してください。透明板を使わない場合もドア枠だけでスライド動作を確認できます。

## Sliding-door assembly / スライドドアの組み立て

1. Print F1, F2 and two F3 frames. Dry-fit one F3 before adding clear inserts. The channel is 1.3 mm and the complete leaf is 0.8 mm thick, leaving 0.25 mm per side in CAD.
2. 必要に応じてF3の裏面へG4透明板を接着します。接着剤が枠の外へはみ出すとレールに当たるため、完全硬化後に厚みと端面を確認してください。
3. Glue F1 behind the storefront threshold with its channel facing upward. Its ends extend 18 mm behind the fixed glazing on both sides of the entrance.
4. Put both leaves into F1: the left leaf closes at X=140–158 mm and the right leaf at X=158–176 mm.
5. Set F2 over the leaves with its channel facing downward. Check full travel, then glue **only F1 and F2** to the fixed structure. Do not glue the leaves.
6. 左ドアはX=122–140 mm、右ドアはX=176–194 mmまで移動すると全開です。固定窓の裏側へ収納されます。突出する取っ手は干渉を避けるため設けていません。

The track ends include stops. Sand only the moving surfaces and keep the track straight while the glue cures. Start with the printed frame alone; add glazing after confirming motion if your printer produces dimensional oversize.

## Floor and wall insertion tabs / 床・壁の差し込み

1. Join A1 to A2 with two K1 keys, then join A3 to A4 with two K1 keys. Each key enters 6 mm into both floor pieces.
2. 前後2列を残り4個のK1で接続します。キーとポケットに少量の接着剤を付け、平らな台の上で床裏が揃うように固定してください。
3. B1–B5 and C1–C3 have their tabs built in. Insert the tabs vertically into the matching slots on the floor, check that each wall is square, then glue.

The keys and tabs provide alignment and reinforce the glued seams; they are not snap locks. 公称クリアランスは周囲0.2 mmです。塗装前に仮差しし、きつい場合はタブ側面を少し研磨してください。スロットを広げすぎると壁が傾くため、床側よりタブ側を調整します。

## Lift-off roof assembly / 被せ屋根の組み立て

1. Join D1/D2 at the front with two K2 keys and D3/D4 at the rear with two K2 keys. Join the front and rear rows using four more K2 keys, forming one 292 × 180 mm roof. Use the four optional J1 backing strips across the quarter seams after checking that they do not cover a key pocket.
2. Print `templates/roof_cap_locator_template_A4.svg` at 100% in landscape orientation. Confirm its 50 mm calibration line.
3. 屋根を裏返し、R1～R8をテンプレート位置へ平らに接着します。R1/R2が前、R3/R4が後、R5/R6が左、R7/R8が右です。
4. After the adhesive cures, lower the roof vertically over the walls. The locator strips enter the wall interior and the roof slab rests on the wall tops.

The nominal locator clearance is 0.35 mm per side. Wall squareness, adhesive thickness and printer calibration affect the real fit. Dry-fit before paint; sand the **outer edges of the locator strips** if the cap is tight. 屋根は持ち上げて外す構成なので、壁には接着しません。

## Existing structure / 本体の組み立て

1. Assemble A1/A2 at the front and A3/A4 at the rear using the K1 keys, making a flat 300 × 202 mm floor.
2. Insert B4/B5 at the rear, B1/B2 at the left and B3 at the right into their matching floor slots. Keep all walls square while gluing.
3. Join C1/C2 along the front and attach C3 at the glazed right corner. The brick panel is on the left when viewed from the parking lot.
4. Fit fixed G1/G2/G3 glazing, then install the sliding-door system before fitting the roof.
5. Insert six E1 guardrails and attach E2 at the doorway.

## Files / ファイル

- `parts/`: 36 individual STL files; print K1 and K2 eight times each.
- `plates/`: eight 180 mm generic 3MF layouts. Optional clear glazing is omitted; optional J1 roof joiners are included.
- `output/assembly.3mf`: doors closed; inspection model.
- `output/assembly_open.3mf`: doors fully open; inspection model.
- `output/interactive_preview.png`, `exploded_preview.png`, `print_layouts.png`: actual exported geometry.
- `templates/door_glazing_template_A4.svg`: two door inserts at actual size.
- `templates/roof_cap_locator_template_A4.svg`: roof underside placement guide at actual size.
- `output/validation.json`: topology, dimensions and nominal mechanism-clearance checks.
- `output/seven_eleven_interactive_print_kit.zip`: complete package.

## Printing and verification / 印刷と検証

A 0.4 mm nozzle and 0.16–0.2 mm layers are reasonable starting points. Print the moving door parts before the full building and compensate XY size in your slicer if the test leaf binds. The roof strips and door frames are thin; allow them to cool before bed removal.

Every STL was checked for closed edges, consistent winding, positive volume and one connected shell. CAD intersection checks report zero solid overlap for doors closed/open, roof locators, floor keys, roof keys and wall tabs in their matching slots. The eight layouts were checked for 5 mm bed margins and spacing.

**CAD上の形状・分割・公称クリアランス確認まで完了しています。** Actual slicing, printing, repeated sliding wear, paint thickness, adhesive buildup and physical fit remain untested. The 0.25 mm door clearance and 0.35 mm roof clearance may need printer-specific adjustment.
