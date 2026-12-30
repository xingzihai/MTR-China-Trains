#!/bin/bash
set -eu
d="$(cd "$(dirname "$0")" && pwd)"
export EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1
exec python3 -u "$d/render.py" "$@"
