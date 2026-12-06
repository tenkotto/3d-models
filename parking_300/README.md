# Parking matched to the store / 店舗幅に合わせた6台用駐車場

The parking base remains **300 mm** wide to match the convenience-store slab, while the six-space row is now centered at **252 mm** wide. The remaining 24 mm on each side represents side circulation or landscaping instead of stretching every parking space to the full store width. The preview uses the exported CAD geometry.

駐車区画は6台のまま、ピッチを42 mmへ修正しました。1/64換算で2.688 mとなり、ゆったりした乗用車区画に近い寸法です。枠線と車止めも新しい区画の中央に合わせています。入口側は高さ0.2 mmから18 mmかけて土台高さ3 mmへ上がる一体型スロープに変更し、トミカが段差を越えずに進入できる形状にしました。**100%・mm単位で読み込み、再度1/64へ縮小しないでください。**

| Feature / 項目 | Size / 寸法 |
| --- | --- |
| Parking overall / 全体 | 300 × 128 × 6 mm |
| Each print half / 印刷パーツ1枚 | 150 × 128 × 6 mm |
| Bay pitch × depth / 区画ピッチ×奥行 | 42 × 78 mm |
| Clear width / 枠線間の有効幅 | 40.8 mm |
| Parking row / 6台分の横幅 | 252 mm |
| Side zones / 左右余白 | 24 mm each |
| Base thickness / 土台厚 | 3 mm |
| Access ramp / 進入スロープ | 18 mm long; 0.2 → 3 mm, about 8.84° |
| Raised marking / 凸枠線 | 1.2 mm wide × 0.6 mm high |
| Wheel stop / 車止め | 22 × 4 × 3 mm, six pieces integrated with base |
| Front approach / 前面通路 | 38 mm + 6 mm margin |
| Store + parking / 店舗との全体 | 300 × 330 mm; height 67 mm |

## Print and assemble / 印刷・組み立て

1. Print **one `parts/parking_left.stl`, one `parts/parking_right.stl`, and two copies of `parts/parking_joiner.stl`**. Both large parts already rest flat at Z=0. Their 150 × 128 mm footprints fit the assumed 180 × 180 mm build area, allowing room around the parts. The thin 0.2 mm ramp nose is the first printable layer; use good first-layer adhesion and do not add a brim across the driving edge unless it will be trimmed flush.
2. 土台・枠線・車止めは各半分に一体化しています。0.4 mmノズル・0.2 mm積層を出発点に設定し、スライス結果を確認してください。単色で印刷し、凸枠線を白、車止めを黄色に塗装できます。
3. Insert one 12 × 6 × 1 mm joiner into each concealed pocket at Y=30 and Y=90 mm, apply adhesive to the keys and cut faces, then bring the halves together on a flat surface. Each pocket has 0.2 mm nominal clearance around the key. The seam follows the middle divider: two 0.6 mm line halves form one 1.2 mm line. Keep the undersides level and minimize the gap.
   このキーは位置合わせと補強用で、スナップロックではありません。きつい場合はポケットではなくキーの側面を少しずつ研磨してください。
4. 組み立て座標は左半分がX=0、右半分がX=150 mm。車止めがある奥側を店舗に向け、店舗土台の前端をY=128 mmに置きます。左右の外端が揃います。店舗との固定具は設けていません。

The **two part 3MF files**, one per half, contain the same shapes with surface colors. These are generic geometry files, not printer-specific projects or G-code; assign filaments and slicing settings in your slicer. For single-color printing, use the STL files.

枠線・車止めは印刷しやすい厚みにしています。42 mmピッチは1/64換算で2.688 m、枠線間40.8 mmは約2.61 m相当です。左右24 mmの帯は歩行スペース、縁石、看板、自転車置場、植栽などに使えます。入口スロープは全幅に連続しており、前端に縁石や垂直な3 mm段差はありません。印刷可能性のため先端に0.2 mmの厚みを残しています。奥行や前面通路は従来どおりなので、手持ちの車の全長・車幅・タイヤ位置で適合を確認してください。

## Files / ファイル

- `parts/`: two printable halves plus one joiner STL; print each half once and the joiner twice.
- `output/parking_300.stl`, `parking_300.3mf`: complete parking assembly, for inspection or a sufficiently large printer.
- `output/base.stl`, `markings.stl`, `wheel_stops.stl`: full-width aligned color parts. Import together as parts of one object with original coordinates preserved. Markings and stops start at Z=3; do not drop them independently onto the bed.
- `output/store_with_parking.3mf`: combined inspection scene, when generated beside the store project. It is not a print layout. The store's separate flat print kit remains in `convenience_store/flat_kit/`.
- `output/*preview.png`, `store_with_parking.png`: actual exported CAD views.
- `output/validation.json`: mesh and dimension checks.
- `parking_300.scad`, `build.py`, `tools/`: editable source, exporter and validation/render helpers.

## Rebuild / 再生成

Run `python3 build.py` with OpenSCAD installed. Add `--preview` in an environment with NumPy and Pillow to render previews; the combined store view additionally requires `../convenience_store/output/store_assembled.3mf`. The ZIP includes the delivered combined view even when that source assembly is unavailable on another machine.

Closed meshes, consistent face winding, one connected solid per half, 150 × 128 × 6 mm bounds, matching split/whole volume, six stop positions, and millimeter units are checked automatically. **スライサーでの確認、実際の印刷、接着面の精度、車両との適合は未確認です。**
