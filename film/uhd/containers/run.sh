#!/bin/bash
set -eu
d="$(cd "$(dirname "$0")" && pwd)"
export EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1
exec taskset -c 8-15 nice -n 12 python3 -u "$d/render.py" "$@"
