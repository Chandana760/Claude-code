#!/bin/bash
# captions inside the IG 3:4 grid (y 240-1680): top band on the wides (y 300) and Claude / Codex close-ups (y 255, above her face),
# her close-ups: top band on the wall above her hair (reference); never on a face
cd "$(dirname "$0")"
CAP_Y=300 CAP_FILL=52,50,48,205 CAP_YS="1:255,2:255,3:255,4:255,5:255,6:255,7:255,8:255,9:255,10:255,12:255,13:255,14:255,15:255,16:255,17:255,18:255,19:255,20:255,21:255" python3 ../first-reel-lowpoly/make_reel.py "${1:-frames}" "${2:-breakfast.mp4}" .
