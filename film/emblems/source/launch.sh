#!/usr/bin/env bash
set -euo pipefail
unset LD_PRELOAD
renice -n 2 -p $$ >/dev/null
cd "$(dirname "$(realpath "$0")")/work"
test -w /dev/dri/renderD128 || { echo "Missing Intel render node. Run with hardware acceleration available.";exit 2; }
exec 9>launcher.lock
flock -n 9
unset MTR_PREVIEW_PACK MTR_OUTPUT MTR_SHARED_READY LIBGL_ALWAYS_SOFTWARE MESA_LOADER_DRIVER_OVERRIDE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/temp" MESA_SHADER_CACHE_DIR="$PWD/temp"
mkdir -p "$TMPDIR"
source env.sh
echo $$ > main.pid
exec python3 -u ../pipeline.py "$@"
