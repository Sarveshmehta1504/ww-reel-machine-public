#!/usr/bin/env bash
# Reference-video analysis: contact sheets for reading scenes, motion and timing.
# Usage: analyze.sh <reference.mp4> <out_dir>
#   sheetN.jpg : 3 fps, 7x3 grid   (scene overview, ~7 s per sheet)
#   fineN.jpg  : 10 fps, 10x6 grid (motion + timing, 6 s per sheet, 1 row = 1 s)
#   k<t>.jpg   : single 540px keyframes for detail study
set -euo pipefail
IN="$1"; OUT="$2"; mkdir -p "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$IN"
ffmpeg -v error -y -i "$IN" -vf "fps=3,scale=270:-1,tile=7x3" "$OUT/sheet%d.jpg"
ffmpeg -v error -y -i "$IN" -vf "fps=10,scale=180:-1,tile=10x6" "$OUT/fine%d.jpg"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
for t in $(awk -v d="$DUR" 'BEGIN{for(i=0.5;i<d;i+=1.5) printf "%.1f ", i}'); do
  ffmpeg -v error -y -ss "$t" -i "$IN" -frames:v 1 -vf scale=540:-1 "$OUT/k$t.jpg"
done
ls "$OUT"
