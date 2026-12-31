#!/bin/bash
# every played test, one after another: round.sh [names]; summary in $KIT/out/round.txt
D="$(cd "$(dirname "$0")" && pwd)"; O="${KIT:-$D/../../../_tools}/out/round.txt"; : > "$O"
declare -A L=([rides]=240 [doors]=220 [reap]=200 [fight]=400 [duel]=380 [deep]=1200 [dawn]=320 [seats]=300 [homes]=330 [lords]=800 [errands]=900 [shops]=340 [loose]=260 [tales]=330 [greats]=900 [six]=560 [vistas]=590)
for n in ${@:-rides doors reap duel deep dawn seats lords errands loose tales homes shops fight six vistas}; do echo "== $n $(date +%H:%M)" >> "$O"; T=${L[$n]:-400} "$D/rides.sh" $n 2>&1 | grep -E "PASS|FAIL|passed|rror" | cut -c1-400 >> "$O"; done; echo "== done $(date +%H:%M)" >> "$O"
