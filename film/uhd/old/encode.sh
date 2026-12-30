#!/bin/bash
set -eu
cd "$(dirname "$0")"
taskset -cp 8-15 $$ >/dev/null
renice -n 12 -p $$ >/dev/null
export OMP_NUM_THREADS=5 OMP_THREAD_LIMIT=6 LP_NUM_THREADS=3 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=4 EGL_PLATFORM=surfaceless PYTHONDONTWRITEBYTECODE=1
python3 -u master.py 0,17 1,21 2,19 3,18 4,18 5,19 6,19 7,17 8,18 9,20 10,19 11,19 12,19 13,19 14,19 15,18 16,19 17,17 18,24 19,18 20,18 21,18
python3 -u tune.py 1,120,240,22 2,432,552,25 18,3840,3960,28 19,3960,3984,28
python3 package.py
python3 qc.py full
