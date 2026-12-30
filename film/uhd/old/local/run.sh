#!/bin/bash
set -euo pipefail
d=$(dirname "$(realpath "$0")")
export PYTHONPATH="$d/../cards/lib:$d/../lib:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1 EGL_PLATFORM=surfaceless
export OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=2
for kind in street port city; do
 nice -n 12 taskset -c 8-15 python3 "$d/render.py" "$kind" "$@"
done
