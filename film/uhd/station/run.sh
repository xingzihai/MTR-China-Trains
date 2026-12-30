#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from a built MTR-China-Trains v1.2.0 source checkout.
set -euo pipefail
taskset -cp "${MTR_CPUS:-8-15}" $$ >/dev/null
renice -n 12 -p $$ >/dev/null
d="$(dirname "$(realpath "$0")")"
export EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1 VELOCITY_TMP="$d" OMP_WAIT_POLICY=PASSIVE
export LP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1 OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1
python3 -P "$d/mesh.py" Metro sh14 cz1 cd3 xz1 xa2 sh1 fz1 lz1
python3 "$d/build.py"
python3 "$d/doors/door.py"
python3 "$d/doors/verify.py"
python3 "$d/render.py" "$@"
if [[ $# == 0 ]]; then python3 "$d/check.py"; fi
