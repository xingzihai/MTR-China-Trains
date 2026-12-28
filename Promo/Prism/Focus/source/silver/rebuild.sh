#!/usr/bin/env bash
# Rebuild the geometric silver stage against the already approved camera passes.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
cd "$src/../../../../.."
export FOCUS_SILVER_TMP="${FOCUS_SILVER_TMP:-/tmp/pfocus/silver}"
export PYTHONPATH="Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
out="$FOCUS_SILVER_TMP"
mkdir -p "$out"
g++ -O3 -ffast-math -std=c++17 -march=native "$src/voxel.cpp" -o "$out/vox"
"$out/vox" "$out" {0..11}
if [[ "${1:-}" = test ]]; then
  python3 "$src/silver.py" all test
  python3 "$src/silver.py" short test
else
  python3 "$src/silver.py" all
  python3 "$src/silver.py" short
  python3 "$src/check.py"
fi
