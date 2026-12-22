#!/bin/bash
# voices (dialogue.wav from voices.py) + soft music bed ducked under the voices -> mix.wav (-14 LUFS)
cd "$(dirname "$0")"
MUSIC=${MUSIC:-0.10}
DUR=$(python3 -c "import json;print(json.load(open('lines.json'))['duration'])")
FO=$(python3 -c "print($DUR-1.5)")
python3 ../idea-reel/soft_music.py $DUR > /dev/null
ffmpeg -v error -y -i dialogue.wav -i music_soft.wav -filter_complex \
"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][vsc];\
[1:a]volume=${MUSIC},afade=t=in:d=1.0,afade=t=out:st=${FO}:d=1.5[mu];[mu][vsc]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=400[mud];\
[v][mud]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 -t ${DUR} mix.wav
