#!/bin/bash
# parse.sh : loads every script as the game would; prints the faults themselves (not what follows from them), silent when all is well
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; 
A=$(for s in game/scripts/*.gd; do n=$(basename $s .gd); timeout 25 $K/godot/Godot_v4.8-stable_win64_console.exe --headless --path game --check-only -s res://scripts/$n.gd 2>&1 | grep -A1 "Parse Error" | grep -v "^--" | paste - - & while [ $(jobs -r | wc -l) -ge 5 ]; do sleep .2; done; done | sed 's/.*Parse Error: //;s/at: GDScript::reload (res:..scripts.//' | sort -u)
B=$(echo "$A" | grep -v "Could not resolve\|Could not parse global\|depended\|Cannot infer\|Could not find type\|not declared in the current" ); [ -n "$B" ] && echo "$B" | head -8 || echo "$A" | head -8
