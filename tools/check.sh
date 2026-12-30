#!/bin/bash
# compile every script; prints only errors
cd "$(dirname "$0")/../game"; for f in scripts/*.gd; do (timeout 25 godot --headless --path . --check-only --script res://$f 2>&1 | grep -A1 'SCRIPT ERROR' | grep -v 'Could not resolve\|^--') & done; wait
