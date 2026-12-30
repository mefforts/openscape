#!/bin/bash
# import changed assets, print only problems
cd "$(dirname "$0")/../game"; timeout 110 godot --headless --path . --import 2>&1 | grep -iE '^(SCRIPT )?ERROR' | awk '!s[$0]++' | head
