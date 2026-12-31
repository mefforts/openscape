#!/bin/bash
# check.sh : parse first, then every check, the second island's in a process of its own; prints failures and the total
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; G=$K/godot/Godot_v4.8-stable_win64_console.exe; O=$K/out
for s in motion player env world main tour gather selftest; do timeout 20 $G --headless --path game --check-only -s res://scripts/$s.gd 2>&1 | grep -A1 "Parse Error" | head -4; done | grep -v "autoload" > $O/parse.log; if [ -s $O/parse.log ]; then cat $O/parse.log; exit 1; fi
timeout -k 3 420 $G --headless --fixed-fps 60 --path game -- --selftest --west > $O/west.log 2>&1 & W=$!
timeout -k 3 420 $G --headless --fixed-fps 60 --path game -- --selftest --span > $O/span.log 2>&1 & V=$!
( timeout -k 3 420 $G --position 6000,3000 --resolution 960x540 --audio-driver Dummy --path game -- --selftest --places > $O/places.log 2>&1; Q=$?; timeout -k 3 420 $G --position 6000,3000 --resolution 960x540 --audio-driver Dummy --path game -- --selftest --wide > $O/wide.log 2>&1; R=$?; exit $((Q + R)) ) & X=$!
timeout -k 3 420 $G --headless --fixed-fps 60 --path game -- --selftest --east > $O/selftest.log 2>&1; A=$?; wait $W; C=$?; wait $V; B=$?; wait $X; echo "exit $A $C $B $?"; cat $O/places.log $O/wide.log $O/west.log $O/span.log >> $O/selftest.log
grep -E "FAIL|SCRIPT ERROR|SHADER ERROR" $O/selftest.log | cut -c1-200; grep "passed," $O/selftest.log | awk '{p+=$1;f+=$3}END{print p" passed, "f" failed"}'
