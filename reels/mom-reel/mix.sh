#!/bin/bash
# voices + soft piano (ducked under the voices) + real rain bed -> mix.wav (-14 LUFS)
cd "$(dirname "$0")"
RAIN=${RAIN:-1.2}; MUSIC=${MUSIC:-0.11}
ffmpeg -v error -y -i dialogue.wav -i music_soft.wav -i rain.wav -filter_complex \
"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][vsc];\
[1:a]volume=${MUSIC}[mu];[mu][vsc]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=400[mud];\
[2:a]volume=${RAIN}[rn];\
[v][mud][rn]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -ac 2 mix.wav
