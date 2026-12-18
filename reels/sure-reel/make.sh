#!/bin/bash
# Assemble the final reel: frames + mix.wav + captions -> sure.mp4
cd "$(dirname "$0")"
set -a; source captions.env; set +a
python3 ../first-reel-lowpoly/make_reel.py "${1:-frames}" "${2:-sure.mp4}" .
