#!/bin/sh
# 把 Overlay Studio 导出的透明动效层合成到画面上，得到无声成片。
# 用法: composite.sh <overlay.mov> <out.mp4> [底图视频]
#   不给底图视频时，用一条深色渐变动画做底（适合纯动效演示）。
#   给底图视频时（如真人口播），它会被缩放到与动效层同尺寸后叠加。
set -e
OVERLAY="$1"
OUT="$2"
BASE="${3:-}"

if [ -z "$BASE" ]; then
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OVERLAY")
  ffmpeg -y -v error \
    -f lavfi -i "gradients=s=1920x1080:c0=0x0b1026:c1=0x1d2b53:c2=0x0e3a45:c3=0x251b4d:speed=0.015:duration=${DUR}:r=30" \
    -i "$OVERLAY" \
    -filter_complex "[0:v][1:v]overlay=0:0,format=yuv420p" \
    -t "$DUR" -c:v libx264 -preset medium -crf 18 -an "$OUT"
else
  ffmpeg -y -v error -i "$BASE" -i "$OVERLAY" \
    -filter_complex "[0:v][1:v]overlay=0:0,format=yuv420p" \
    -c:v libx264 -preset medium -crf 18 -an -shortest "$OUT"
fi
echo "wrote $OUT"
