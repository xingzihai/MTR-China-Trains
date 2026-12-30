#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -eu
d="$(dirname "$(realpath "$0")")"
export PYTHONPATH="$d/../lib:${PYTHONPATH:-}" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EGL_PLATFORM=surfaceless
export VELOCITY_TMP="$d/cache"
mkdir -p "$VELOCITY_TMP"
base="$d/../old"
test -f "$base/coast/mesh.py" || base="$d/.."
python3 "$d/provenance.py"
python3 -P "$base/coast/mesh.py" Urban bjy sjt gzh szlh
python3 "$d/pixel.py" "$@"
