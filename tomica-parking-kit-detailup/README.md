# Tomica Parking Kit — 1/64 Detail-Up Pack

This is a non-destructive accessory pack for the original `tomica-parking-kit`.
元データにはパラメトリックCADソースが含まれていなかったため、ダブテール、柱穴、
スロープ、0.3 mmのはめ合いを変更せず、後付け方式でディテールアップしています。

## New two-level garage / 遊べる2階建て版

The new `two_level_*` files form a separate, fully drivable two-level garage;
they do not modify the original three-level mesh. This version follows the
finished concept image: an open concrete frame, perpendicular parking rows,
a central two-way aisle, rear ramp, entrance gantry, signal and booth.

The ground floor is enclosed by 16 mm-high concrete safety walls. The west
side remains open only for two separate 47 mm nominal lanes: eastbound `IN`
and westbound `OUT`. Each retains 44 mm of true clearance after the walls and
median. A low median, two directional arrows, two speed bumps, two
barriers and two signal positions make the routes visually distinct.
子供が1階へ手を入れられるよう、外周は天井まで塞ぐ壁ではなく、完成イメージと
同じ腰壁形式です。

`entrance -> 94 mm center aisle -> 91 mm east circulation lane -> 55 mm rear ramp -> 91 mm west circulation lane -> 94 mm upper aisle`

Each floor has sixteen 40 × 82 mm perpendicular spaces, and every ground-floor
space has both painted boundary lines and its own wheel stop. 駐車スペースと車路は
分離され、壁厚・ライン・柱を差し引いた実効寸法でも、駐車奥行79 mm、中央車路
86 mm、左右の循環路82.5 mmを確保しています。The reinforced frame uses
the original eight keyed columns plus a separate fourteen-piece retrofit
support kit. 既に印刷した1階床と2階床は再印刷不要です。The add-on kit
contains two freestanding east-side posts and twelve U-channel posts that clip
over the existing 3 mm walls. Each of the six removable upper-floor tiles has
at least three non-collinear supports after the kit is fitted. The upper deck
still lifts off in six sections, leaving 50 mm of clear space below it.

Open `two_level_ground_preview.3mf` to inspect the unobstructed first-floor
parking layout and vehicle path. Start from `two_level_assembly.3mf` to inspect
the complete placement. A new build uses sixteen structural print files; an
already-printed build needs only `two_level_retrofit_column_kit.3mf`. Floor tiles
use two 4 mm-deep flush dovetail tags per seam with 0.3 mm side clearance.
Unlike plain alignment tongues, their wider heads resist horizontal pull-apart;
the parts are assembled vertically and can still be lifted apart for service.
The same system now locks the entrance to 1F, both ramp halves to each other,
the ramp foot to 1F, and the ramp head to 2F. 接着剤は必須ではなく、子供の
遊び方に合わせて最終固定する場合だけ少量使う想定です。The optimized
3 × 2 split keeps every floor tile at or below 158 × 163 mm, leaving at least
28.5 mm of nominal edge margin on a 220 × 220 mm bed. Actual slicer placement
still depends on the printer's real usable area and selected profile.

Assembly order is bottom-up: join the six 1F tiles, lower the entrance and the
east ramp half into their sockets, lower the west ramp half over the centre
tags, attach the twelve wall clips and two floor posts, then place the six 2F
tiles onto the original column keys, retrofit supports and upper-ramp tags.
2階床は柱キーとスロープ上端タグに上から差し込むため、水平方向にはずれにくく、
上に持ち上げれば1階の遊び・メンテナンス用に取り外せます。

### Retrofit column installation / 後付け柱の取り付け

Print only `two_level_retrofit_column_kit.3mf` when the rest of the garage is
already complete. The plate contains two 49.6 mm floor posts, twelve 38.8 mm
wall-clip posts, two 10 mm caps and twelve 8 mm caps. まずキャップなしで仮組みし、
2階床にガタが残る柱だけに0.4 mmキャップを1枚追加します。

- Place the two floor posts at `x=371 mm`, on the front and rear edges of the
  center aisle (`y=82/176 mm`). Fix only their bottom pads after a dry fit.
- Clip four posts to the front wall and four to the rear parking wall at
  `x=131/211/291/371 mm`.
- Clip two posts to each side wall at `y=41/217 mm`. The slot is 3.4 mm wide,
  giving 0.2 mm clearance per side over the existing 3 mm wall.
- Lower the deck vertically. If a post is too tight, do not force it; omit its
  cap or lightly sand the cap. If loose, add the supplied cap before gluing.

壁クリップ柱は着脱式、床置き柱は底面のみ少量接着する想定です。2階床側は
接着せず、後から取り外せる状態を保ってください。

## Child-play mode / 子供向けプレイ機能

Start with `play_plate.3mf`. It adds the parts that make the garage enjoyable
to operate while keeping the setting believable:

- two print-in-place lifting barriers with captured moving arms;
- a red/green ramp signal pair;
- a parking attendant/payment booth;
- two low-profile speed bumps that cars can drive over.

ゲートは部品を組み立てる方式ではなく、可動アームを本体内に保持した一体印刷です。
印刷後、アームをゆっくり動かして固着を外し、既存ゲート柱の側面へ接着します。
「赤信号で止まる → ゲートを上げる → 坂を上る → 指定階へ駐車する」という遊びが
でき、実際の自走式駐車場らしい流れを残しています。

The earlier CCTV, mirrors, bollards and other scale details are optional display
parts. For active play, use only securely glued parts and remove anything that
can detach. This model is not a certified toy. 小さな部品は誤飲のおそれがあるため、
口に物を入れる年齢の子供には使用せず、必ず大人が状態を確認してください。

## What is included / 収録内容

| File | Quantity in file | Use |
|---|---:|---|
| `guardrail_8x` | 8 | 72 mm modular safety rails for optional edge protection |
| `wall_lights` | 4 | Wall/ceiling lights with short conduit detail |
| `cctv_pair` | 2 | Wall-mounted security cameras |
| `convex_mirror_pair` | 2 | 640 mm-scale traffic mirrors |
| `ticket_machine` | 1 | Entrance ticket/payment machine |
| `ev_charger_pair` | 2 | EV chargers with screen/socket/cable relief |
| `fire_cabinet_pair` | 2 | Wall-mounted fire equipment cabinets |
| `drain_grate` | 1 | 48 mm linear drainage grate |
| `bollards` | 8 | Safety bollards on individual bases |
| `signs` | 5 | `1F`, `2F`, `RF`, and two direction arrows |
| `gantry_stripe_overlay` | 1 | 66 × 5 mm paint-guide overlay for the existing gate bar |
| `plate` | 1 | Compact 158 × 92 mm sample/equipment plate |
| `play_plate` | 1 | Two moving gates, two signals, booth and speed bumps |
| `barrier_gate_pair` | 2 | Captured print-in-place lifting barriers |
| `ramp_signal_pair` | 2 | Large red/green traffic signal housings |
| `attendant_booth` | 1 | Robust parking attendant/payment booth |
| `speed_bump_pair` | 2 | 48 mm-wide tactile speed bumps |
| `two_level_base_fw/fc/fe/rw/rc/re` | 6 | Ground-floor tiles, columns, 16 bays and separate aisle |
| `two_level_deck_fw/fc/fe/rw/rc/re` | 6 | Removable upper-floor tiles, 16 bays and concrete fascia |
| `two_level_entry` | 1 | Separate IN/OUT lanes, median, speed bumps and two dovetail tags |
| `two_level_ramp_w/e` | 2 | Support-free rear ramp with dovetail locks at centre and both landings |
| `two_level_retrofit_column_kit` | 1 plate | 2 floor posts, 12 wall-clip posts and optional 0.4 mm fit caps; no floor reprint required |
| `two_level_assembly.3mf` | 1 | Assembled reference scene; not intended as a single print |
| `two_level_ground_preview.3mf` | 1 | Upper deck hidden for 1F parking and route inspection |
| `two_level_ground_preview.png` | 1 | Plan-view image of the exposed 1F layout |
| `two_level_overview.png` | 1 | Render made directly from the assembled 3MF geometry |

Each printable item is supplied as both binary STL and 3MF. `detail_up.scad` is
the accessory source, `play_features.scad` contains the moving features, and
`two_level_parking.scad` is the editable garage source. 各部品はサポートなしの
印刷方向で書き出しています。

## Recommended print setup / 推奨印刷設定

- FDM, 0.4 mm nozzle, 0.16–0.20 mm layer height.
- Three walls, 15% infill, no support.
- For a new build, print all sixteen garage parts in the supplied orientation.
  For an existing build, print only `two_level_retrofit_column_kit.3mf`.
  Each structural part has a Z=0 contact surface; the retrofit wall clips use
  only short 3.4 mm bridges and do not require support.
  Z=0 contact surface. The largest floor tile is 158 × 163 mm, so a brim can be
  used on a nominal 220 mm bed if the selected profile needs one.
- Use a brim only for the upright `bollards` if bed adhesion is weak.
- Print the raised signs face-up. A filament change at the final 0.6 mm makes
  the text easy to read.
- The `gantry_stripe_overlay` is only 0.8 mm thick; print it face-up at
  0.16 or 0.20 mm layers.
- For the moving barrier, do not enable horizontal expansion or elephant-foot
  compensation that closes the 0.5 mm mechanism clearance. Let the part cool
  completely, then free the arm gently by hand.

小物なので、最初は `plate.3mf` を1枚だけ試し刷りし、文字・細線・接着面を確認して
ください。特に1.6 mmの手すりは、造形後に温かいうち無理に曲げないでください。

## Suggested placement / 取付例

1. Install optional `guardrail` modules only where extra edge protection is
   wanted. Printed flat, they are rotated 90° for installation and can be
   trimmed or overlapped to suit the revised 319 mm depth.
2. Place CCTV cameras at the entry gate and ramp turn. Convex mirrors work best
   at the blind ramp corners.
3. Put the ticket machine immediately inside the west entrance, keeping the
   94 mm center aisle clear.
4. Wall lights and fire cabinets can be attached to the closed north wall or
   column faces. EV chargers suit two ground-floor parking bays.
5. Set the drain grate across a flat approach or beside the ramp; do not place
   it on the moving/fit surfaces of the ramp joints.
6. Glue the 66 mm overlay to the face of the existing 68 mm gantry bar, centered
   with 1 mm margin at each end. Paint alternating recesses yellow/black.

差し込みの摩擦だけで組み立て可能です。永久固定する場合は、少量の瞬間接着剤または
模型用接着剤をタグ周辺だけに使用してください。車路、柱穴、デッキ継ぎ目にはみ出すと
組立や走行に影響します。

## Color ideas / 塗装案

- Guardrails and lights: galvanized silver or light gray.
- CCTV and ticket machine: off-white/dark gray.
- Convex mirrors: orange frame with silver mirror face.
- Fire cabinets: red; EV chargers: white with blue/green accents.
- Bollards and gantry overlay: alternating yellow/black hazard markings.
- Drain grate: gunmetal with a dark wash.

## Validation status / 検証範囲

`verify_stl.py` checked all 35 STL exports for:

- exact binary STL structure;
- finite coordinates and Z=0 bed contact;
- zero degenerate triangles;
- zero non-manifold/boundary edges.

All 35 passed. The barrier was also checked as two separate closed mesh shells,
and CAD collision checks were clear at both 0° and 90°. This confirms CAD mesh
geometry only. `verify_route.py` confirms sixteen 1F spaces and sixteen wheel
stops. It checks the actual 39.2 × 79 mm clear parking area, 86 mm two-way aisle
past the columns, 82.5 mm side circulation clearance past the retrofit wall
clips, 44 mm entrance
and exit lanes, 55 mm ramp roadway and 50 mm clear height against a reference
72 × 32 × 28 mm car envelope. 公称寸法だけでなく、壁・白線・後付け柱を引いた実効寸法で
検証しています。The clear bay depth, two-way aisle and one-way ramp also
meet the audited 1/64 equivalents of 5.0 m, 5.5 m and 3.5 m respectively.

`verify_print_split.py` checks all sixteen garage parts in their exported print
orientation. The six base tiles and six deck tiles are 158 × 163 mm maximum,
all parts touch Z=0, and no large downward-facing surfaces remain. It also checks
the bed-edge allowance, 0.3 mm connector clearance, column/seam separation,
the 3/4/4 supports on each front/rear tile (8 original + 14 retrofit = 22),
and the dovetail-locked ramp split and landings. Small bridges are limited to
the shallow connector and wall-clip features. 16部品すべてがこのCAD検証に合格しています。

The rear ramp is now 382 mm long with 70 mm parabolic easing at both the ground
and upper landings. Average grade is 13.9% (7.9°); the central maximum is
16.99% (9.6°), within the 17% audit limit, and the first/last 5 mm segment is
only 0.6% (0.3°).
`verify_ramp_clearance.py` moves a conservative 72 mm car model with a 44 mm
wheelbase, 14 mm front/rear overhangs and only 1.5 mm underside clearance over
the actual 5 mm-faceted surface. 最小バンパー・腹下クリアランスは0.51 mmで、
接触なしの判定です。The eased portions use part of each nominal 91 mm rear
side lane, but remain part of the drivable surface rather than becoming an
obstruction.

ただし、実機でのスライス、印刷、デッキのはめ合い、スロープの摩擦、実物の
トミカの最小旋回、子供の手の入りやすさは未確認です。This is a CAD and mesh
validation result, not a completed physical play test. First print the ramp and
one adjoining section if you want to confirm rolling and grip before the full
build.

Run the checker from this folder with:

```sh
python3 verify_stl.py
python3 verify_route.py
python3 verify_ramp_clearance.py
python3 verify_print_split.py
```

## Re-exporting

On the Mac used for this pack, the native Homebrew OpenSCAD build was not usable,
so the Rosetta application binary was used:

```sh
./export_all.sh
```
