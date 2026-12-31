#!/bin/bash
F=$("$(dirname "$0")/parse.sh"); [ -n "$F" ] && { echo "NOT STARTED, script fault: $F"; exit 1; }
# look.sh NAME view... : render at 1080p with costs, tile at half size into results/NAME.jpg
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; mkdir -p ../results; PY=$(realpath "$K")/blender-5.3.1-windows-x64/5.3/python/bin/python.exe; export GODOT="$(cygpath -m "$(realpath "$K")")/godot/Godot_v4.8-stable_win64_console.exe"
N=$1; shift; V=(); for v in "$@"; do V+=("$v@ms=${MS:-120}"); done
rm -f ../results/$N.full.jpg ../results/$N.jpg; timeout -k 3 170 "$PY" tools/views.py ../results/$N.full.jpg 1920x1080 --keep=../results/$N "${V[@]}" 2>&1 | grep -E "^cost|^prof|KeyError|SHADER|SCRIPT|Parse|gdshader|scripts/|NOT REND" | sed 's/_ms-[0-9]*.png//'
"$PY" -c "
from PIL import Image
i=Image.open('../results/$N.full.jpg');i.resize((i.width//2,i.height//2),Image.LANCZOS).save('../results/$N.jpg',quality=90)"; rm -f ../results/$N.full.jpg
