#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run at repository root.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
export OMP_THREAD_LIMIT=4 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 EGL_PLATFORM=surfaceless VELOCITY_TMP="$here" PYTHONDONTWRITEBYTECODE=1
python3 -P "$here/../coast/mesh.py" Urban lr5 sy ha hs njql ts gzhp sytr
python3 -P "$here/render.py" "$@"
