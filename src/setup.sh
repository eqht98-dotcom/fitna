#!/bin/bash
# Rebuild the Fitna workspace from this repo: src/ → /home/claude/{data,fitna,logo}
set -e; S="$(cd "$(dirname "$0")" && pwd)"
mkdir -p /home/claude; cp -r "$S/data" "$S/fitna" "$S/logo" /home/claude/
cd /home/claude/data && npm install --silent && pip install -q --break-system-packages mendeleev cairosvg pillow
echo "ready: cd /home/claude/data && node gen.mjs && python3 verify_gen.py && python3 build.py && cd ../fitna && python3 assemble.py"
