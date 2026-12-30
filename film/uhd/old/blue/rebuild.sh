#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from the MTR-China-Trains repository root. Requires sibling coast/mesh.py.
set -euo pipefail
taskset -cp "${MTR_CPUS:-8-15}" $$ >/dev/null
renice -n 12 -p $$ >/dev/null
d="$(cd "$(dirname "$0")" && pwd)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 LP_NUM_THREADS=1 OMP_THREAD_LIMIT=2 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$d/../lib:$d/../cards/lib:${PYTHONPATH:-}"
export VELOCITY_TMP="$d"
if [[ ! -f "$d"/../coast/mesh.py ]]; then python3 "$d"/../coast/build.py; fi
cp "$d"/../coast/mesh.py "$d"/mesh.py
cp Promo/Velocity/source/make.py "$d"/make.py
python3 "$d"/make.py
python3 "$d"/mesh.py Metro cq1 sx1 jh1 fs2 km1
python3 "$d"/mesh.py Rail df4b df8b
python3 "$d"/mesh.py Urban csm
python3 "$d"/render.py --rebuild "$@"
if [ "$#" -eq 0 ]; then python3 "$d"/verify.py;fi
