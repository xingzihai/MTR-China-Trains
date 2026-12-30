#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -eu
taskset -cp 8-15 $$ >/dev/null
renice -n 12 -p $$ >/dev/null
here="$(dirname "$(realpath "$0")")"
export PYTHONPATH="$here/../lib:${PYTHONPATH:-}" OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 OMP_THREAD_LIMIT=1 EGL_PLATFORM=surfaceless
if [[ ! -e "$here/miniature4k.so" || "$here/miniature4k.cpp" -nt "$here/miniature4k.so" ]]; then
 g++ -O3 -ffast-math -march=native -std=c++17 -fPIC -shared "$here/miniature4k.cpp" -o "$here/miniature4k.so"
fi
python3 -u "$here/render.py" "$@"
