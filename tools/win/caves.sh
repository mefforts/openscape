#!/bin/bash
# caves.sh [--quick] names : carve them one after another (SIDE=2: two at a time), then join the list
cd "$(dirname "$0")/.."; K="${KIT:-../_tools}"; B="$(ls -d ../$K/blender-*/ | head -1)"; Q=; [ "$1" = --quick ] && { Q=--quick; shift; }; mkdir -p ../.cache
for n in "$@"; do "$B/blender.exe" -b --factory-startup --python-exit-code 1 --python caves.py -- $n $Q > ../.cache/cave_$n.txt 2>&1 & while [ $(jobs -rp | wc -l) -ge ${SIDE:-1} ]; do sleep .5; done; done; wait
"$(ls "$B"/*/python/bin/python.exe | head -1)" caves.py join | cut -c1-600
