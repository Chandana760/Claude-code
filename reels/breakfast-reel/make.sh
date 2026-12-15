#!/bin/bash
# captions inside the IG 4:5 grid (y 285-1635): top band on wide / Claude / Codex shots (blurred wall behind),
# lower band on her close-ups (over her sleeve, never her face)
cd "$(dirname "$0")"
CAP_Y=300 CAP_FILL=52,50,48,205 CAP_YS="6:1440,8:1440,13:1440,15:1440,17:1440,19:1440,21:1440" python3 ../first-reel-lowpoly/make_reel.py "${1:-frames}" "${2:-breakfast.mp4}" .
