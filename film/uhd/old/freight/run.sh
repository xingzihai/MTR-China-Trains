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
python3 "$d/../coast/build.py"
python3 "$d/build.py"
bash "$d/mesh.sh"
python3 "$d/uhd.py" "$@"
if [ "$#" -eq 0 ];then python3 "$d/../coast/verify.py" "$d";fi
