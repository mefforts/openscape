#!/bin/bash
F=$("$(dirname "$0")/parse.sh"); [ -n "$F" ] && { echo "NOT STARTED, script fault: $F"; exit 1; }
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; PICS="$(cygpath -m "$PWD/../results/rides")" timeout -k 3 ${T:-110} $K/godot/Godot_v4.8-stable_win64_console.exe --position 6000,3000 --resolution 1280x720 --audio-driver Dummy --path game -- --selftest --${1:-rides} $2 > $K/out/rides.log 2>&1; grep -E "PASS|FAIL|SCRIPT|res://|passed," $K/out/rides.log | awk '!s[$0]++' | head -30 | cut -c1-220
