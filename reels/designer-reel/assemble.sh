#!/bin/bash
# Final reel: 3D frames (rendered on twos, ad range skipped) + captions + mix.wav (make_reel.py), then the ad laid in at full 24 fps.
# usage: bash assemble.sh FRAMES_DIR  -> designer_reel_final.mp4 (1080x1920, 9:16)
set -e
cd "$(dirname "$0")"
F=$1
read AD0 AD1 < <(python3 -c "import json;a=json.load(open('lines.json'))['ad'];print(a[0],a[1])")
A=$(python3 -c "print(int($AD0*24)+1 | 1)")            # last rendered frame before the ad (odd)
B=$(python3 -c "f=int($AD1*24)+1; print(f if f%2 else f-1)")   # first frame that shows after the ad ends (odd)
[ -f $F/f$(printf %05d $B).jpg ] || python3 ../first-reel-lowpoly/animate.py -- --ep . --frames $F --start $B --end $B --step 2 --res 720x1280 --samples 12 > /dev/null 2>&1
for ((f=A+2; f<B; f+=2)); do [ -f $F/f$(printf %05d $f).jpg ] || cp $F/f$(printf %05d $A).jpg $F/f$(printf %05d $f).jpg; done   # under the ad
set -a; . ./captions.env; set +a
python3 ../first-reel-lowpoly/make_reel.py $F reel_noad.mp4 .
ffmpeg -v error -y -i reel_noad.mp4 -i ad/xmas3/ad_final.mp4 -filter_complex \
 "[1:v]scale=1080:1920,fps=24,setpts=PTS-STARTPTS+$AD0/TB[ad];[0:v][ad]overlay=0:0:enable='between(t,$AD0,$AD1)':eof_action=pass,format=yuv420p[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 17 -preset slow -r 24 -c:a copy -movflags +faststart designer_reel_final.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate:format=duration -of compact designer_reel_final.mp4
