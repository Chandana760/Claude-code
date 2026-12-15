#!/bin/bash
# captions inside the IG 3:4 grid (y 240-1680): top band on the wides (y 300) and Claude / Codex close-ups (y 255, above her face),
# lower band on her close-ups (over her sleeve, never her face)
cd "$(dirname "$0")"
CAP_Y=300 CAP_FILL=52,50,48,205 CAP_YS="1:255,2:255,3:255,4:255,5:255,6:1440,7:255,8:1440,9:255,10:255,12:255,13:1440,14:255,15:1440,16:255,17:1440,18:255,19:1440,20:255,21:1440" python3 ../first-reel-lowpoly/make_reel.py "${1:-frames}" "${2:-breakfast.mp4}" .
