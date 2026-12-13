#!/bin/bash
# Final reel: frames at 720x1280 on twos (12 samples, like the designer reel) -> captions + mix.wav -> mcp_reel_final.mp4 (1080x1920)
# usage: bash final.sh FRAMES_DIR   (run bash mix.sh first: animate.py takes the length from mix.wav)
set -e
cd "$(dirname "$0")"
F=$1
python3 ../first-reel-lowpoly/animate.py -- --ep . --set classroom --frames $F --step 2 --res 720x1280 --samples 12
set -a; . ./captions.env; set +a
python3 ../first-reel-lowpoly/make_reel.py $F mcp_reel_final.mp4 .
ffprobe -v error -show_entries stream=width,height,r_frame_rate:format=duration -of compact mcp_reel_final.mp4
echo FINAL_DONE
