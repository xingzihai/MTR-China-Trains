#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# bash run_a.sh [--check] [all | coast street local ...]
set -euo pipefail
d="$(dirname "$(realpath "$0")")"
export MTR_ROOT="$(realpath "$d/../..")"
repo="$MTR_ROOT/MTR-China-Trains"
cd "$repo"
export PYTHONPATH="$d:$MTR_ROOT/retime_lib:$d/pnglib:$d/lib:$d/cards/lib:$d/../lib:${PYTHONPATH:-}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LP_NUM_THREADS=1 RAYON_NUM_THREADS=1 EGL_PLATFORM=surfaceless OMP_WAIT_POLICY=PASSIVE
export COAST_FINE="$repo/Fine" SILVER4K_OUT="$d/silver"
unset MTR_PREVIEW_PACK VELOCITY_TMP FOCUS_INK ISLE_HARBOR CROSS_TMP SHIFT_TMP
scenes=(coast street local ink silverplus silver freight cross)
check=0
if [[ ${1:-} = --check ]]; then check=1; shift; fi
if [[ ${1:-all} = all ]]; then set -- "${scenes[@]}"; fi
frames() {
 python3 - "$d" "$1" <<'PY'
from pathlib import Path
import csv, sys
root, scene=Path(sys.argv[1]),sys.argv[2]
with (root/'shots.tsv').open() as f:
    shots=[r for r in csv.DictReader(f,delimiter='\t') if r['source'].startswith(scene+'/frames/')]
assert len(shots)==dict(coast=5,street=16,local=4,ink=7,silverplus=9,silver=1,freight=19,cross=8)[scene], scene
from acut import samples
good=0
expected=sum(len(samples(row["key"])) for row in shots)
for row in shots:
    assert row['render']=='native' and Path(row['source']).name==row['key']
    for i,_ in samples(row["key"]):
        f=root/row['source']/f'{i:03d}.png'
        if not f.is_file():continue
        with f.open('rb') as src:
            ok=src.read(24)==bytes.fromhex('89504e470d0a1a0a0000000d4948445200000f0000000870')
            src.seek(-12,2)
            ok &= src.read()==bytes.fromhex('0000000049454e44ae426082')
        if not ok:raise ValueError(f'Invalid UHD PNG: {f}')
        good+=1
print(f'{scene}: {good}/{expected} UHD frames')
sys.exit(0 if good==expected else 3)
PY
}
shared() {
 if [[ ${MTR_SHARED_READY:-0} != 1 ]]; then
  ( flock -x 9; python3 "$d/coast/build.py" ) 9>"$d/coast/.build.lock"
  export MTR_SHARED_READY=1
 fi
}
incomplete=0
for s in "$@";do
 case "$s" in
   coast|street|local|ink|silverplus|silver|freight|cross) ;;
   *) echo "Unknown scene $s" >&2; exit 2;;
 esac
 if [[ $s == silver || $s == silverplus ]]; then exec 8>"$d/$s/.render.lock"; flock -x 8; fi
 if frames "$s"; then continue; else code=$?; [[ $code = 3 ]] || exit "$code"; fi
 if [[ $check = 1 ]]; then incomplete=1; continue; fi
 case "$s" in
   coast|freight) shared; bash "$d/$s/run.sh";;
   silverplus)
     shared
     if [[ -z "${MTR_SKY:-}" ]];then
       for sky in "$MTR_ROOT/Promo/Velocity/source/sky.png" "$repo/Promo/Velocity/source/sky.png" "$d/silverplus/sky.png"; do
         if [[ -f "$sky" ]]; then export MTR_SKY="$sky";break;fi
       done
     fi
     [[ -f "${MTR_SKY:-}" ]] || { echo 'MTR_SKY must point to the Velocity 8192x1080 environment map.' >&2;exit 2; }
     MTR_ROOT="$repo" bash "$d/$s/run.sh";;
   silver) python3 "$d/silver/src/silver4k.py";;
   cross) bash "$d/cross/run.sh" --render;;
   *) bash "$d/$s/run.sh";;
 esac
 frames "$s"
done
exit "$incomplete"
