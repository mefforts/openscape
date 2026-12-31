#!/bin/bash
# carve.sh names... : carves landforms, four at a time
cd "$(dirname "$0")/.."; K="${KIT:-../../_tools}"; export BL="$K/blender-5.3.1-windows-x64/blender.exe"
printf "%s\n" "$@" | xargs -P 4 -I{} sh -c 'timeout 580 "$BL" -b --factory-startup --python-exit-code 1 --python carve.py -- {} 2>&1 | grep -E "crowns|near|Error|line [0-9]|rror:"'
