#!/bin/sh
# 把口播混到 sound-effects 过带后的 after.mp4 上，并做响度达标。
# 用法: final_mix.sh <after.mp4> <口播音频> <口播起始延迟ms> <final.mp4>
# 目标: 综合响度约 -16 LUFS、真峰值 < -4 dBFS（与 sound-effects 的标准一致，
#       给口播留出峰值余量，所以 loudnorm 的 TP 设为 -5）。
set -e
AFTER="$1"
VOICE="$2"
DELAY_MS="${3:-700}"
OUT="${4:-final.mp4}"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$AFTER")

ffmpeg -y -v error -i "$AFTER" -i "$VOICE" \
  -filter_complex "[1:a]adelay=${DELAY_MS}:all=1,apad=whole_dur=${DUR}[voice];[0:a][voice]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-5:LRA=11[aout]" \
  -map 0:v -map "[aout]" -t "$DUR" -c:v copy -c:a aac -b:a 160k "$OUT"

echo "== 终检 =="
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
ffmpeg -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^    I:|Peak:" || true
echo "wrote $OUT"
