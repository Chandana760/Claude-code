#!/bin/bash
# Assemble the final reel: frames + mix.wav + captions -> retell.mp4
cd "$(dirname "$0")"
set -a; source captions.env; set +a
python3 ../first-reel-lowpoly/make_reel.py "${1:-frames}" "${2:-retell.mp4}" .
