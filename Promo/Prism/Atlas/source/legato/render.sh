#!/usr/bin/env bash
# The complete original workspace must still be present.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
export LEGATO_TMP="${LEGATO_TMP:-/tmp/patlas/legato}"
mkdir -p "$LEGATO_TMP"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE
export PYTHONDONTWRITEBYTECODE=1
for variant in short all; do
    python3 "$src/stems.py" "$variant"
    python3 "$src/legato.py" "$variant"
    python3 "$src/master.py" "$variant" | tee "$LEGATO_TMP/$variant.log"
done
python3 "$src/continuity.py" | tee "$LEGATO_TMP/dips.log"
