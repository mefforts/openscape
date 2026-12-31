#!/bin/bash
# benchfull.sh : the tour's chapters full screen, nothing else running; figures into out/bench_full.txt
cd "$(dirname "$0")/../.."; K="${KIT:-../_tools}"; G=$K/godot/Godot_v4.8-stable_win64_console.exe; O=$K/out
i=0; for L in wake,king,keep,hall,mere,chapel,larkspur,city mesa,jungle,frost,sea,span,vile,kiln,elder road,steppe,vale,walkers,haywain,lamps,glow; do i=$((i+1)); timeout 230 $G --path game --audio-driver Dummy -- --screen=4 --bench=$L > $O/f$i.log 2>&1; grep -E "fps|Resolution" $O/f$i.log | cut -c1-110; done | tee $O/bench_full.txt
