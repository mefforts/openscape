#!/bin/bash
# build/Openscape-windows.zip
cd "$(dirname "$0")/../game"; mkdir -p ../build/windows; timeout 110 godot --headless --path . --export-release Windows ../build/windows/Openscape.exe 2>&1 | grep -iE "^(script )?error" ; cd ../build; rm -f Openscape-windows.zip; zip -q -6 -r Openscape-windows.zip windows; ls -la Openscape-windows.zip
