#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
: "${MTR_ROOT:=$PWD}"
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1 EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1
d="$(cd "$(dirname "$0")" && pwd)"
u="$(dirname "$d")"
export PYTHONPATH="$u/lib:$u/cards/lib:${PYTHONPATH:-}" VELOCITY_TMP="$d"
cd "$MTR_ROOT"
if [[ "$d/build.py" -nt "$d/silver.so" || ! -f "$d/silver.so" || ! -f "$d/lens.so" || ! -f "$d/glass.so" || ! -x "$d/vox" ]]; then python3 "$d/build.py"; fi
python3 -P "$u/coast/mesh.py" Urban byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202
python3 -u "$d/render.py" "$@"
