#!/bin/bash
# render scripted views on the software Vulkan driver: tools/shoot.sh list.json [WxH]
cd "$(dirname "$0")/../game"; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
O=$(../tools/check.sh); [ -n "$O" ] && { echo "$O"; exit 1; }
timeout ${T:-280} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --audio-driver Dummy --resolution ${2:-1280x720} -- --shots=$1 2>&1 | grep -vE '^(Godot|Vulkan|$)' | grep -v 'GDScript backtrace\|^ *\[' | awk '!s[$0]++' | head -${LN:-30}
