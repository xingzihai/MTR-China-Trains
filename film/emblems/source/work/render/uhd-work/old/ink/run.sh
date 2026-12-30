#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run at repository root, e.g. bash "$UHD/old/ink/run.sh"
set -euo pipefail
export EGL_PLATFORM=surfaceless OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OMP_WAIT_POLICY=PASSIVE OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
d=$(cd "$(dirname "$0")" && pwd)
export VELOCITY_TMP="$d/cache"
python3 "$d/mesh.py" Metro gz18
python3 "$d/mesh.py" Rail qz25t hxd3d 25t cr200j ss9g ss8
python3 -u "$d/rebuild.py" --all
python3 "$d/check.py"
