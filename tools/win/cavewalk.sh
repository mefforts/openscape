#!/bin/bash
# cavewalk.sh [names] : every way through each cave on foot, without a window and faster than life, two at a time
F=$("$(dirname "$0")/parse.sh"); [ -n "$F" ] && { echo "NOT STARTED, script fault: $F"; exit 1; }
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; L="$@"; [ -z "$L" ] && L="way slot well kiln gullet"
for n in $L; do timeout -k 3 ${T:-200} $K/godot/Godot_v4.8-stable_win64_console.exe --headless --fixed-fps 60 --path game -- --selftest --caves --only=$n > $K/out/cave_$n.txt 2>&1 & while [ $(jobs -rp | wc -l) -ge 2 ]; do sleep .3; done; done; wait
for n in $L; do echo "== $n"; grep -E "PASS|FAIL|SCRIPT|res://scripts|passed," $K/out/cave_$n.txt | awk '!s[$0]++' | head -14 | cut -c1-700; done
