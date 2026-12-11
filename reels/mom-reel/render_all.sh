#!/bin/bash
# Render the mom reel at 720x1280 (upscaled to 1080x1920 in make_reel): odd frames first, then even frames.
cd "$(dirname "$0")"
python3 ../first-reel-lowpoly/animate.py -- --ep . --frames frames --step 2 --start 1 --end 1176 --res 720x1280 --samples 12 > render_odd.log 2>&1
python3 ../first-reel-lowpoly/animate.py -- --ep . --frames frames --step 2 --start 2 --end 1176 --res 720x1280 --samples 12 > render_even.log 2>&1
echo done > render_done.txt
