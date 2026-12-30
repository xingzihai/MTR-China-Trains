#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
d="$(dirname "$(realpath "$0")")"
unset MTR_PREVIEW_PACK
export PYTHONDONTWRITEBYTECODE=1 EGL_PLATFORM=surfaceless OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$d/../lib:${PYTHONPATH:-}"
python3 -B "$d/render.py" "$@"
if [ "$#" -eq 0 ];then
    python3 -B "$d/verify.py" --full
fi
