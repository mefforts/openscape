#!/bin/bash
# reviewrun.sh LETTER : the 32 roadside views that review.py wrote, eight at a time, to results/rvL0..3.jpg
D="$(cd "$(dirname "$0")" && pwd)"; L=$1; for q in 0 1 2 3; do V=(); for i in 0 1 2 3 4 5 6 7; do V+=(rv${L}_$(printf %02d $((q*8+i)))); done; MS=40 "$D/look.sh" rv$L$q "${V[@]}"; done
