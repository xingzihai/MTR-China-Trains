#!/usr/bin/env bash
# 在包含 Fine、Promo 的 MTR 工程目录中运行。重写本片四个视频及本片页面。
set -eu
cd "$(dirname "$0")/../../.."
d=Promo/Shift/source
p=Promo/Prism/source
old=Promo/Velocity/source
export PYTHONPATH="$p:$old:$d:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=3 THREADS=5
export PRISM_TMP="$(mktemp -d /tmp/prism-rebuild.XXXXXXXX)"
export SHIFT_TMP="$PRISM_TMP/shift"
export OMP_WAIT_POLICY=PASSIVE ENC_THREADS=3
mkdir -p "$SHIFT_TMP"
export VELOCITY_TMP="$SHIFT_TMP/vehicles"
mkdir -p "$VELOCITY_TMP"
printf '本轮中间片目录  %s\n' "$PRISM_TMP"
g++ -O3 -ffast-math -march=native -std=c++17 -fopenmp -fPIC -shared "$old/speed.cpp" -o "$VELOCITY_TMP/frame.so"
for series in Rail Metro Urban; do python3 "$old/vehicle.py" "$series"; done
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

g++ -O3 -ffast-math -march=native -std=c++17 -fopenmp -fPIC -shared "$p/glass.cpp" -o "$PRISM_TMP/glass.so"
python3 "$p/arcade.py" short all
python3 "$p/ink.py" short all
python3 "$p/mirror.py" short night all
LP_NUM_THREADS=1 python3 "$p/comic.py" short all
LP_NUM_THREADS=2 python3 "$p/table.py"
for test in arcade ink mirror comic; do python3 "$p/${test}_check.py"; done
python3 "$p/score.py" short all
python3 "$p/scorecheck.py" > "$p/scorecheck.txt"
python3 "$p/assemble.py" both
python3 "$p/assemble.py" mux short all
python3 "$p/poster.py"
python3 "$p/stills.py"
python3 "$p/guide.py"
python3 "$p/qa.py" short all > "$p/verification.txt"
(cd Promo/Prism && sha256sum Prism-*.mp4 > SHA256SUMS.txt)
