#!/usr/bin/env bash
# 在包含 Fine、Promo 的 MTR 工程目录中运行。重写本片四个视频及本片页面。
set -eu
cd "$(dirname "$0")/../../.."
d=Promo/Shift/source
old=Promo/Velocity/source
export PYTHONPATH="$old:$d:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=3 THREADS=5
export SHIFT_TMP="$(mktemp -d /tmp/shift-rebuild.XXXXXXXX)"
export VELOCITY_TMP="$SHIFT_TMP/vehicles"
mkdir -p "$VELOCITY_TMP"
printf '本轮中间片目录  %s\n' "$SHIFT_TMP"
g++ -O3 -ffast-math -march=native -std=c++17 -fopenmp -fPIC -shared "$old/speed.cpp" -o "$VELOCITY_TMP/frame.so"
for series in Rail Metro Urban; do python3 "$old/vehicle.py" "$series"; done
python3 "$d/timeline.py"
python3 "$d/buildlens.py"
python3 "$d/alpine.py"
python3 "$d/launch.py" video
python3 "$d/street.py"
python3 "$d/gravity.py" short all
python3 "$d/depot.py" all
python3 "$d/cabsee.py"
python3 "$d/freight.py"
for ver in short all; do python3 "$d/race.py" "$ver" 1440 0 movie; done
python3 "$d/atlas.py" all
python3 "$d/travel.py" short all
python3 "$d/mix.py"
python3 "$d/mixcheck.py" > "$d/mixcheck.txt"
python3 "$d/conform.py" short all
python3 "$d/race.py" all 2560 4 poster
python3 "$d/poster.py"
python3 "$d/stills.py"
python3 "$d/guide.py"
python3 "$d/review.py" short all > "$d/verification.txt"
(cd Promo/Shift && sha256sum Shift-*.mp4 > SHA256SUMS.txt)
