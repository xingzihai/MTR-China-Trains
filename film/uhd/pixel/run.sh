#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -eu
d="$(dirname "$(realpath "$0")")"
export PYTHONPATH="$d/../lib:${PYTHONPATH:-}" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EGL_PLATFORM=surfaceless
export VELOCITY_TMP="$d/cache"
taskset -cp 8-15 $$ >/dev/null
renice -n 12 -p $$ >/dev/null
base="$d/../old"
test -f "$base/coast/mesh.py" || base="$d/.."
python3 "$d/provenance.py"
python3 -P "$base/coast/mesh.py" Urban bjy sjt gzh szlh
python3 "$d/pixel.py" "$@"
