#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from MTR-China-Trains project root on Linux with Intel EGL, with CPU affinity inherited from the render launcher.
set -eu
mode=${1:-all}
base="$(realpath "$(dirname "$0")"/..)"
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1
if [[ $mode == all || $mode == bridge ]]; then
for part in taoyuan lake sunset classic;do
 python3 "$base/bridge/rebuild.py" "$part"
done
fi
if [[ $mode == all || $mode == rain ]]; then
export VELOCITY_TMP="$base/rain"
python3 -P "$base/coast/mesh.py" Urban tpyel wu2
python3 -P "$base/coast/mesh.py" Metro tp381 khred tj1 cc1 nj1 wh2 heb1 wl1 xm1
python3 "$base/rain/rebuild.py" --build
python3 "$base/rain/rebuild.py" --classic --build
fi
