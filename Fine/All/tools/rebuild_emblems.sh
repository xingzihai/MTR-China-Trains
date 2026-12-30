#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Only produces local files. Does not install packs into an instance.
set -euo pipefail
cd "$(dirname "$0")/../../.."
source4="${1:-inputs/ChinaTrains-Precision-MTR4-1.21.4.zip}"
out="${2:-out}"
mkdir -p "$out"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
a=Fine/All/tools
n=ChinaTrains-Emblems-MTR4-1.21.4.zip
m=ChinaTrains-Emblems-MTR3-NTE-1.20.1.zip
python3 "$a/emblems.py" --input "$source4" --out "$out/intermediate/$n"
python3 "$a/lettering.py" --base "$out/intermediate" --out "$out"
python3 compat/mtr3/build.py --input "$out/$n" --out "$out/$m"
python3 compat/mtr3/validate.py "$out/$m"
python3 "$a/check_roundel_uv.py" "$out/$n" 512 144 32 16 --allow-painted
python3 "$a/precision_geometry.py" "$out/$n" "$out/geometry.csv"
(cd "$out";sha256sum -c "$n.sha256" "$m.sha256")
