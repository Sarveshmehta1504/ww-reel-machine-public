#!/usr/bin/env bash
# Word-level transcription with whisper.cpp -> words.min.json ([{t,s,e}] seconds)
# Usage: transcribe.sh <input.mp4|wav> <out_dir> [whisper_dir] [model.bin]
set -euo pipefail
IN="$1"; OUT="$2"; WDIR="${3:-${WHISPER_DIR:-}}"; MODEL="${4:-${WHISPER_MODEL:-}}"
[ -n "$WDIR" ] || { echo "Set whisper.cpp dir (arg 3 or WHISPER_DIR)"; exit 1; }
CLI="$WDIR/build/bin/whisper-cli"; [ -x "$CLI" ] || CLI="$WDIR/build/bin/whisper-cli.exe"
[ -n "$MODEL" ] || MODEL=$(ls "$WDIR"/*.bin "$WDIR"/models/*.bin 2>/dev/null | grep -v for-tests | head -1)
mkdir -p "$OUT"
ffmpeg -v error -y -i "$IN" -ar 16000 -ac 1 "$OUT/vo16.wav"
ffmpeg -v error -y -i "$IN" -vn -c:a aac -b:a 192k "$OUT/vo.m4a"
"$CLI" -m "$MODEL" -f "$OUT/vo16.wav" -ml 1 -sow -ojf -of "$OUT/words" -l en > /dev/null 2>&1
node "$(dirname "$0")/words.js" "$OUT/words.json" "$OUT/words.min.json"
rm -f "$OUT/vo16.wav"
