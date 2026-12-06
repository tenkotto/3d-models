#!/bin/zsh
set -euo pipefail
cd -- "${0:A:h}"

openscad_bin=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
detail_parts=(guardrail guardrail_8x wall_lights cctv_pair convex_mirror_pair \
              ticket_machine ev_charger_pair fire_cabinet_pair drain_grate \
              bollards signs gantry_stripe_overlay plate)
play_parts=(barrier_gate barrier_gate_pair ramp_signal_pair attendant_booth \
            speed_bump_pair play_plate)
two_level_parts=(base_fw base_fc base_fe base_rw base_rc base_re \
                 deck_fw deck_fc deck_fe deck_rw deck_rc deck_re \
                 entry ramp_w ramp_e retrofit_column_kit)

export_parts() {
  local source=$1
  shift
  local p
  for p in "$@"; do
    arch -x86_64 "$openscad_bin" -q --export-format binstl \
      -D "part=\"$p\"" -o "$p.stl" "$source"
    arch -x86_64 "$openscad_bin" -q \
      -D "part=\"$p\"" -o "$p.3mf" "$source"
  done
}

export_parts detail_up.scad "${detail_parts[@]}"
export_parts play_features.scad "${play_parts[@]}"

for p in "${two_level_parts[@]}"; do
  arch -x86_64 "$openscad_bin" -q --export-format binstl \
    -D "part=\"$p\"" -o "two_level_$p.stl" two_level_parking.scad
  arch -x86_64 "$openscad_bin" -q \
    -D "part=\"$p\"" -o "two_level_$p.3mf" two_level_parking.scad
done

arch -x86_64 "$openscad_bin" -q -D 'part="assembly"' \
  -o two_level_assembly.3mf two_level_parking.scad
arch -x86_64 "$openscad_bin" -q -D 'part="ground_preview"' \
  -o two_level_ground_preview.3mf two_level_parking.scad

python3 verify_stl.py
python3 verify_route.py
python3 verify_ramp_clearance.py
python3 verify_print_split.py
