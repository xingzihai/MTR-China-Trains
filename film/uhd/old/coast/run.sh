#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
taskset -cp "${MTR_CPUS:-8-15}" $$ >/dev/null
renice -n 12 -p $$ >/dev/null
export OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LP_NUM_THREADS=2 RAYON_NUM_THREADS=2
export PYTHONDONTWRITEBYTECODE=1 EGL_PLATFORM=surfaceless
d="$(realpath "$(dirname "$0")")"
export PYTHONPATH="$d/../cards/lib:$d/../lib:${PYTHONPATH:-}"
export VELOCITY_TMP="$d" COAST_TMP="$d"
python3 "$d/build.py"
g++ -shared -fPIC -O3 -ffast-math -std=c++17 -fopenmp -march=native "$d/coast.cpp" -o "$d/coast.so"
python3 "$d/mesh.py" Rail emu800 emu900 temu1000 temu2000 emu3000
python3 "$d/uhd.py" "$@"
if [ "$#" -eq 0 ];then python3 "$d/verify.py";fi
