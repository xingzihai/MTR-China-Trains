#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Native 4K frames for the 62 Emblems DISCO shots from these six sequences.
# bash run_b.sh [--check] [all | seasons rain bridge blue race dash ...]
set -euo pipefail
old=$(dirname "$(realpath "$0")")
export MTR_ROOT=$(realpath "$old/../..")
cd "$MTR_ROOT/MTR-China-Trains"
export PYTHONPATH="$old:$old/../../retime_lib:$old/pnglib:$old/lib:$old/cards/lib:$old/../lib:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export EGL_PLATFORM=surfaceless MTR_GALLERY_RENDERER=gpu OMP_WAIT_POLICY=PASSIVE
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 LP_NUM_THREADS=1 RAYON_NUM_THREADS=1
unset FRAMES MTR_PREVIEW_PACK VELOCITY_TMP SHIFT_TMP PRISM_TMP SURGE_TMP
export DASH4K_OUT="$old/dash" RACE4K_OUT="$old/race"
check=0
if [[ ${1:-} == --check ]]; then check=1; shift; fi
if [[ ${1:-all} == all ]]; then set -- seasons rain bridge blue race dash; fi
frames() {
 python3 -P - "$old" "$1" "$2" <<'PY'
from pathlib import Path
import csv, struct, sys
from filmclock import shot,offset
root,scene,mode=sys.argv[1:]
root=Path(root)
with (root/'shots.tsv').open(encoding='utf-8-sig') as f:
    rows=[r for r in csv.DictReader(f,delimiter='\t') if r['source'].startswith(scene+'/')]
assert len(rows)==dict(blue=8,seasons=8,bridge=14,rain=11,dash=17,race=4)[scene]
stamp=max((Path('Fine')/s/'pack/assets/mtr/mtr_custom_resources.json').stat().st_mtime_ns for s in ['Rail','Metro','Urban'])
def valid(p):
    try:
        if p.stat().st_mtime_ns < stamp:return False
        with p.open('rb') as f:
            if f.read(24)!=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>II',3840,2160):return False
            f.seek(-12,2)
            return f.read()==b'\x00\x00\x00\x00IEND\xaeB\x60\x82'
    except OSError:return False
def preserve(p):
    if p.is_file():
        anchor=p.with_suffix(p.suffix+'.incomplete')
        while anchor.exists():anchor=anchor.with_name(anchor.name+'.old')
        p.rename(anchor)
files=[root/r['source']/f'{offset(r["key"],scene)+j:03d}.png' for r in rows for j,_ in shot(r["key"])]
bad=[p for p in files if not valid(p)]
print(f'[{scene}] {len(files)-len(bad)}/{len(files)} Emblems DISCO UHD PNG frames ready')
if bad:
    if mode=='resume':
        for p in bad:preserve(p)
        for row in rows:
            p=root/scene/'frames'/(row['key']+'.buf')
            if p.exists() and (p.stat().st_mtime_ns<stamp or p.stat().st_size!=3840*2160*8):
                preserve(p)
    print('  first missing or incomplete:',bad[0])
    sys.exit(3)
PY
}
status=0
for stage in "$@"; do
 case "$stage" in seasons|rain|bridge|blue|dash|race) ;; *) echo "Unknown scene: $stage" >&2; exit 2;; esac
 if ((check)); then frames "$stage" check || status=1; continue; fi
 if frames "$stage" resume; then continue; else rc=$?; [[ $rc == 3 ]] || exit "$rc"; fi
 case "$stage" in
   seasons) bash "$old/seasons/run.sh" --build;;
   rain|bridge) bash "$old/bridge/render.sh" "$stage";;
   blue) bash "$old/blue/rebuild.sh";;
   race|dash) python3 -P "$old/$stage/src/${stage}4k.py" all;;
 esac
 frames "$stage" check
done
exit "$status"
