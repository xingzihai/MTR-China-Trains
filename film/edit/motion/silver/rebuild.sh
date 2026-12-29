#!/usr/bin/env bash
# Run from the MTR project root. Use --reprint to reuse the camera pass.
set -eu
src="$PWD/Promo/Prism/Focus/source/silver"
glass="$PWD/Promo/Prism/source"
here="$(cd "$(dirname "$0")" && pwd)"
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "${1:-}" != "--reprint" ]; then python3 -B "$here/harbor_camera.py"; fi
cd "$here"
g++ -I "$src" -I "$glass" -std=c++17 -O3 -fopenmp -march=native silver_tram.cpp -o print
./print | ffmpeg -nostdin -v error -y -threads 1 -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i pipe:0 -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 24 -sc_threshold 0 -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart khlrt-part.mp4
mv khlrt-part.mp4 khlrt.mp4
