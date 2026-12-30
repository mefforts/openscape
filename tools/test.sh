#!/bin/bash
# gameplay self-test: real player, real world, fixed 60 Hz, no renderer needed
cd "$(dirname "$0")/../game"; timeout 170 godot --headless --fixed-fps 60 --path . -- --selftest 2>&1 | grep -E "PASS|FAIL|passed|SCRIPT|at: .*res://" | awk '!s[$0]++' | head -${1:-60}
