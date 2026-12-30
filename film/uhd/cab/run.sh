#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
d="$(dirname "$(realpath "$0")")"
export PYTHONPATH="$d/../lib:${PYTHONPATH:-}"
export EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec taskset -c "${MTR_CPUS:-8-15}" nice -n 12 python3 -B "$d/render.py" "$@"
