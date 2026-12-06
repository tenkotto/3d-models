# Seven-Eleven-inspired store / 1:64 コンビニ模型

**Latest printable revision / 最新版:** [flat_kit/README.md](flat_kit/README.md) includes a lift-off roof cap with internal locator strips and two manually sliding entrance doors. The store footprint remains 300 × 202 mm. 以下の説明には旧固定ドア版の情報が含まれます。

This model uses the **Seven-Eleven Misato Kamihikona store / セブン‐イレブン三郷上彦名店** as its exterior reference. The official March 15, 2024 release provides a clear photograph of the façade and glazed right corner.

- [Official source and exterior photograph](https://www.sej.co.jp/company/news_release/news/2024/202403151300.html)
- [Full-size reference photograph](https://www.sej.co.jp/var/rev0/0008/7975/12434112450.png)

写真で確認した、左端のレンガ調壁、大きな窓と上部の横桟、両開き風の入口、右側へ回り込むガラス面、オレンジ・緑・赤の帯、歩道と防護柵を模型に取り入れました。写真は資料として閲覧し、配布ファイルには複製していません。

**This is a photo-based interpretation, not a measured architectural replica.** The footprint, window counts, precise spacing and heights are model-design choices. Unseen side and rear walls and the roof treatment are inferred. The logo is a simplified hand-drawn interpretation. The interior is hollow, with no shelves or equipment. Doors are fixed.

実測図面がないため、店舗の実寸を正確に1/64へ縮小したものではありません。1/64の車と並べるための寸法設定で、細いサッシや柵は造形しやすい太さに調整しています。

## Dimensions and placement / 寸法と並べ方

| Item | Model size |
| --- | --- |
| Store module including sidewalk / 店舗台座込み | 300 × 202 × 67 mm |
| Nominal building footprint / 建物本体 | 288 × 174 mm |
| Nominal full-size equivalent / 建物の実寸換算・推定 | 18.432 × 11.136 m |
| Existing parking / 既存の6台用駐車場 | 216 × 128 mm |
| Combined footprint / 合計設置範囲 | 300 × 330 mm |
| Ground slab / 台座 | 3 mm, matching the parking |
| Sidewalk top / 歩道上面 | Z = 5 mm, 2 mm above parking |
| Largest individual printed footprint | 150 × 202 mm |

Put the store behind the wheel-stop edge of the parking lot. Center the 216 mm parking module in front of the 300 mm store: it leaves 42 mm on each side. Both slabs sit on the same table. They are separate modules without a connecting latch.

原点は店舗台座の左手前・底面です。組み合わせ用3MFでは店舗をY=128 mm、駐車場をX=42 mmに配置しています。駐車場の元データとサイズは変更していません。

## Files / ファイル

- `print_parts/*.stl`: use these for printing; already oriented and moved onto Z=0. Print one of each, except **six copies of `rail.stl`**.
- `output/store_assembled.3mf`: colored model in its assembled position, for inspection and reference. Colors are not assigned to printer filaments.
- `output/store_assembled.stl`: assembled geometry for viewing; use the separated parts for printing and a removable roof.
- `output/store_with_parking.3mf`: store and original parking arranged together for viewing; not a printer-specific project.
- `output/store_with_parking.png`, `store_preview.png`, `store_front.png`: previews rendered from the actual exported meshes.
- `output/decals_A4.svg`: full-size, editable fascia, logo and window stickers.
- `output/glazing_templates_A4.svg`: full-size clear-window cutting templates.
- `store.scad`: editable CAD source; `part` selects individual parts, `print_orientation` selects the flat print orientation.
- `output/validation.json`: topology, dimensions, print orientation and parking-file integrity checks.

## Parts and assembly / パーツと組み立て

| Print file | Copies | Size in print orientation, mm | Use |
| --- | ---: | --- | --- |
| `shell_left.stl` / `shell_right.stl` | 1 each | 150 × 202 × 63 | Base, floor, side and back walls |
| `facade_left.stl` | 1 | 144 × 58 × 4.48 | Brick, left windows, fascia and logo |
| `facade_right.stl` | 1 | 144 × 58 × 3 | Right windows, door and fascia |
| `side_return.stl` | 1 | 58 × 30 × 3 | Glazed right corner frame |
| `roof_left.stl` / `roof_right.stl` | 1 each | 146 × 180 × 4 | Removable roof halves |
| `glass_left.stl` | optional 1 | 114.6 × 41.2 × 0.5 | Opaque/transparent printed window backing |
| `glass_right.stl` | optional 1 | 141.4 × 41.2 × 0.5 | Right window backing |
| `glass_side.stl` | optional 1 | 41.2 × 25.6 × 0.5 | Corner window backing |
| `rail.stl` | **6** | about 25.8 × 15.70 × 1.55 | Flattened rear face for printing |
| `mat.stl` | 1 | 32 × 6 × 0.5 | Door mat |

1. Glue the two shell halves along their straight center edges, on a flat surface. Their combined width is 300 mm. These are plain butt joints, not snap fits.
2. Glue the two façade halves together, then set them on the sidewalk. The façade extends from X=6 to X=294 mm, with its front at Y=20 mm and bottom at Z=5 mm. Keep the brick wall on the left when viewed from the front.
3. Add the right corner return behind the façade, from Y=22.4 to 50 mm. Align its stripes with the front stripes.
4. Attach the glazing behind the frames. For a more realistic finish, use clear sheet cut from the templates instead of printing the three glass STL parts.
5. Join the two roof halves to each other. Rest the completed roof on top of the walls and fascia. **Do not glue it to the walls if you want it removable.** There is no friction-fit locating rim or latch.
6. Insert six guardrails into the sidewalk holes. Their straight leg centers are 24 mm apart. The 2.2 mm sockets allow 0.2 mm radial clearance around the nominal 1.8 mm rails. Dry-fit first; these clearances have not been physically tested.
7. Add the mat at the entrance and apply the optional window/fascia decals.

透明板は厚さ0.2～0.5 mm程度を想定し、窓枠の裏側へ貼る構成です。印刷用のガラスSTLは代替品です。カラーのプレビューではガラスを水色の不透明面として表示しています。窓の帯と「たばこ・酒」表示は3MFの見本に含めていますが、印刷部品ではデカールで仕上げます。

## Printing / 印刷

Import the part STLs at **100%, in millimeters**. Do not scale by 1/64 again. The supplied orientations put the façade backs and the flattened rail backs on the bed. The roof has a flat underside and prints with its raised parapet upward. The shells print upright with an open front and top.

A 0.4 mm nozzle with 0.16–0.2 mm layers is a starting point, not a tested printer profile. A 0.6 mm nozzle may lose the 0.4 mm mortar grooves and small logo detail. Use decals for the tiny lettering. Thin glass and mat plates can be replaced by sheet material.

最大パーツは150 × 202 mmです。造形範囲に加え、ブリムやスカートの余裕も確認してください。柵は細いため、6個を作る前に1個を試し印刷して差し込みを確認すると調整しやすくなります。

Print SVG sheets on A4 at actual size, with fit-to-page disabled. Measure the 50 mm calibration line before cutting. SVG colors and printed colors may differ from the screen.

## Validation and rebuild / 検証と再生成

`python3 build_store.py` exports all parts and verifies closed edges, consistent winding, positive volume, one connected solid per printable file, bed dimensions and total assembled dimensions. It also checks that the original parking STL remains unchanged.

The build also checks eight nominal assembly interfaces, including the façade/corner, roof/body, glazing/frame and rail/socket pairs. Intersections must have less than 0.001 mm³ of solid volume; intended surface contacts are allowed. Results are saved in `output/assembly_clearance_checks.json`. These are CAD interference checks, not a guarantee of physical fit.

Run `python3 make_templates.py` to regenerate SVG sheets. Run `python3 render_store.py` in an environment with Pillow and NumPy to regenerate the three previews and the combined 3MF. OpenSCAD is required for model export.

**実施済みなのはCAD・メッシュの検証です。** スライサーでの確認、試し印刷、接着・透明板・柵の実物フィット、実店舗の寸法照合は未実施です。プリンター固有の設定やG-codeは含めていません。
