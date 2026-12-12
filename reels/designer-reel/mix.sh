#!/bin/bash
# voices + soft music (ducked under the voices) [+ ad_audio.wav under the ad if present] -> mix.wav (-14 LUFS)
cd "$(dirname "$0")"
MUSIC=${MUSIC:-0.11}
read AD0 AD1 < <(python3 -c "import json;a=json.load(open('lines.json'))['ad'];print(a[0],a[1])")
if [ -f ad_audio.wav ]; then AD="-i ad_audio.wav"; N=3; AMIX="[v][mud][2:a]"; else AD=""; N=2; AMIX="[v][mud]"; fi
ffmpeg -v error -y -i dialogue.wav -i music_soft.wav $AD -filter_complex \
"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][vsc];\
[1:a]volume=${MUSIC},volume=eval=frame:volume='1-0.95*clip((t-${AD0}+0.4)/0.4\,0\,1)*clip((${AD1}+0.4-t)/0.4\,0\,1)'[mu];[mu][vsc]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=400[mud];\
${AMIX}amix=inputs=${N}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 mix.wav
