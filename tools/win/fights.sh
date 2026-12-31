#!/bin/bash
# fights.sh : the long checks one after the other: the camp, the lamplighter, the three deeps, the ending (about 25 minutes)
cd "$(dirname "$0")/../.."; for q in "fight 330" "duel 360" "deep 900" "dawn 300"; do set -- $q; echo "== $1"; T=$2 tools/win/rides.sh $1; done
