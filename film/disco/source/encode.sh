#!/bin/bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/work"
source env.sh
cd "$UHD"
exec python3 -Bu batch.py >>"$here/encode.log" 2>&1
