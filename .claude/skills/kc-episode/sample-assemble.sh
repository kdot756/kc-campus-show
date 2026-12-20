#!/usr/bin/env bash
# 5 s sample mp4 (derived from /workspace/kc-renders/diag/sample35v4/assemble.sh): frames F0..F0+149 at 540x960 + captions (size 100) + the episode mix audio.
# usage: bash sample-assemble.sh <EP number e.g. 37> <first frame> <version e.g. v1> [caption highlight colour, default #FFB703] [font file, default Bungee]
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"   # repo root = show folder
PY=$(command -v python3 || command -v python)
set -e; N=$1; F0=$2; VER=$3; COL=${4:-#FFB703}; FONT=${5:-$REPO/kit/fonts/Bungee-Regular.ttf}; NF=150
D=${KC_SAMPLE_OUT:-$REPO/renders-local/sample$N}
A="$REPO/Audio/EP$N"
PREV=${KC_PREVIEW_OUT:-$REPO/renders-local/preview}; mkdir -p "$PREV"
OUTMP4="$PREV/ep$N-sample-5s-$VER.mp4"
SS=$("$PY" -c "print(($F0-1)/30)")
"$PY" "$REPO/kit/tools/caption-frames.py" "$A/captions-timings.tsv" - $("$PY" -c "print(($F0+$NF-1)/30)") 30 "$FONT" 0 1080 480 100 "$COL" 2>/dev/null \
 | ffmpeg -loglevel error -y -f rawvideo -pixel_format bgra -video_size 1080x480 -framerate 30 -i - -vf "trim=start_frame=$((F0-1)):end_frame=$((F0-1+NF)),setpts=PTS-STARTPTS,scale=540:240" -c:v png -f mov "$D/cap.mov"
ffmpeg -loglevel error -y -framerate 30 -start_number $F0 -i "$D/f%04d.png" -i "$D/cap.mov" -ss $SS -t 5 -i "$A/EP$N-mix.wav" \
 -filter_complex "[0][1]overlay=0:475,format=yuv420p[v]" -map "[v]" -map 2:a -frames:v $NF -c:v libx264 -crf 22 -preset fast -c:a aac -b:a 160k -af "loudnorm=I=-14:TP=-1.5" "$OUTMP4"
ls -la "$OUTMP4"
# overview strip (every 6th frame): ffmpeg -v error -y -i "$OUTMP4" -vf "select='not(mod(n\,6))',scale=216:-1,tile=13x2" -frames:v 1 "$PREV/ep$N-sample-5s-$VER-strip.jpg"
