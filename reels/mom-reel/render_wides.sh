#!/bin/bash
# Re-render only the wide shots (desk change); every other frame stays as approved.
cd "$(dirname "$0")"
mkdir -p frames_wide
for r in "420 464" "976 1023" "1106 1176"; do
  set -- $r
  python3 ../first-reel-lowpoly/animate.py -- --ep . --frames frames_wide --step 1 --start $1 --end $2 --res 720x1280 --samples 12 >> render_wides.log 2>&1
done
echo done > wides_done.txt
