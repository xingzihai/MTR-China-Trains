#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
test -f work/render/input/完整版混音.wav || { echo "Run restore.py first, then launch from the prepared directory."; exit 2; }
test -w /dev/dri/renderD128 || { echo 'Intel VA-API render node unavailable'; exit 2; }
unset MTR_PREVIEW_PACK MTR_OUTPUT MTR_SHARED_READY LIBGL_ALWAYS_SOFTWARE MESA_LOADER_DRIVER_OVERRIDE
exec 9>launch.lock
flock -n 9 || { echo "Another P2 launch is active"; exit 2; }
source work/env.sh
exec python3 -Bu launch.py "$@"
