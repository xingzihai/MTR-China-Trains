#!/bin/bash
set -euo pipefail
d="$(realpath "$(dirname "$0")")"
export VELOCITY_TMP="$d" OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1
python3 "$d/../coast/mesh.py" Rail c70 hxd3 25b hxd3c hxd2 hxd1 25g gq70 p70 hxd1c 25k df4d hxd1d
python3 "$d/../coast/mesh.py" Metro sz11 hz19 dg2 wzs1 gz3 cd18
