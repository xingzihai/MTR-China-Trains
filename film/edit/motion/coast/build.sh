#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from the MTR root with the Fine, Promo/Velocity, Promo/Shift and
# Promo/Prism sources restored. Use a Python installation providing ModernGL,
# Pillow and NumPy. OpenCV and ffprobe are optional, for the audit script.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "${COAST_TMP:-$here}"
export COAST_TMP="$(cd "${COAST_TMP:-$here}" && pwd)"
export VELOCITY_TMP="$COAST_TMP"
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=3 OMP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE PYTHONDONTWRITEBYTECODE=1
python3 Promo/Velocity/source/vehicle.py Rail emu800 emu900 temu1000 temu2000 emu3000
g++ -shared -fPIC -O3 -ffast-math -std=c++17 -fopenmp -march=native "$here/coast.cpp" -o "$COAST_TMP/coast.so"
python3 "$here/match.py" "$@"
