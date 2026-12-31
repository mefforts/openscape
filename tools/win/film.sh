#!/bin/bash
F=$("$(dirname "$0")/parse.sh"); [ -n "$F" ] && { echo "NOT STARTED, script fault: $F"; exit 1; }
# film.sh NAME ids,ids : plays chapters of the film, keeps a frame every 2 s and tiles them into results/NAME.jpg
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; mkdir -p ../results; D=$(cygpath -m "$(realpath "$K")")/out/film; mkdir -p "$D"; find "$D" -name '*.jpg' -delete
SNAP=$D timeout ${T:-170} $K/godot/Godot_v4.8-stable_win64_console.exe --path game --position 6000,3000 --audio-driver Dummy --resolution 1280x720 -- --tour=$2 2>&1 | grep -E "^film|SCRIPT|Parse|res://" | awk "!s[\$0]++" | head -30 
$K/blender-5.3.1-windows-x64/5.3/python/bin/python.exe - "$D" ../results/$1.jpg <<'P'
import sys,glob
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/*.jpg'));n=len(F);c=4;W=480;H=270
o=Image.new('RGB',(W*c,H*((n+c-1)//c)))
for i,f in enumerate(F): o.paste(Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS),(i%c*W,i//c*H))
o.save(sys.argv[2],quality=88);print(n,'frames')
P
