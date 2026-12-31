#!/bin/bash
# world.sh [quick|west] : layout (west = only the second island, from kept tables), then far light, flight and import side by side
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; export PYTHONUTF8=1; P=$(realpath "$K")/blender-5.3.1-windows-x64/5.3/python/bin/python.exe; O=$(realpath "$K")/out; mkdir -p $O; t0=$SECONDS
cd tools; "$P" $([ "$1" = west ] && echo west.py || echo layout.py) > $O/layout.log 2>&1 || { tail -15 $O/layout.log; exit 1; }; grep instances $O/layout.log | cut -c1-60; [ "$1" = west ] || "$P" crowd.py | tail -1; echo "layout $((SECONDS-t0)) s"
if [ -z "$1" ]; then "$P" farlight.py > $O/far.log 2>&1 & "$P" farlight.py --west > $O/far2.log 2>&1 & "$P" flight.py > $O/flight.log 2>&1 & fi; (cd ..; timeout 400 $K/godot/Godot_v4.8-stable_win64_console.exe --headless --path game --import > $O/import.log 2>&1) & wait
[ -z "$1" ] && { tail -qn1 $O/far.log $O/far2.log; grep -c "'ok': True" $O/flight.log; grep -E "False|FAILED" $O/flight.log | cut -c1-200; }; grep -iE "error" $O/import.log | head -5 | cut -c1-200; echo "world $((SECONDS-t0)) s"
