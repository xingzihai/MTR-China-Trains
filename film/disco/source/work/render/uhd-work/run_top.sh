#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Render the eight original camera sequences from the unpacked Precision models.
# Usage: bash run_top.sh [all|intro|pixel|yard|station|cab|containers|fly|end] [...]
#        bash run_top.sh --check [scene ...]   (only verify existing frames)
set -euo pipefail
u="$(dirname "$(realpath "$0")")"
export MTR_ROOT="$(dirname "$u")"
cd "$MTR_ROOT/MTR-China-Trains"
export PYTHONPATH="$u/lib:${PYTHONPATH:-}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export EGL_PLATFORM=surfaceless MTR_GALLERY_RENDERER=gpu OMP_WAIT_POLICY=PASSIVE
export OMP_NUM_THREADS=4 OMP_THREAD_LIMIT=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
export TABLE_MSAA=4 CAB_MSAA=4
unset MTR_PREVIEW_PACK TABLE_DIR START_FRAME END_FRAME FORCE
scenes=(intro pixel yard station cab containers fly end)
check=0
if [[ ${1:-} == --check ]]; then check=1; shift; fi
if [[ ${1:-all} == all ]]; then set -- "${scenes[@]}"; fi
frames() {
 python3 - "$1" "$u" "$2" <<'PY'
from pathlib import Path
import csv, struct, sys
scene, root, mode=sys.argv[1:]
base=Path(root)/scene/'frames'
with Path('film/edit/170.tsv').open() as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==170 and all(int(r['start_frame'])==96+i*24 for i,r in enumerate(rows))
ranges={'intro':[(0,96)], 'pixel':[(744,840)], 'yard':[(1272,1656)],
        'station':[(1680,1872)], 'cab':[(1872,2064)],
        'containers':[(2952,2976),(3048,3072)], 'fly':[(4152,4272)], 'end':[(4272,4656)]}
import retime
def expected():
    for first,end in ranges[scene]:
        for n in range(first,end,24):
            standalone=scene in ('intro','end','fly')
            dest=base if scene in ('intro','end') else base/('smt' if scene=='fly' else rows[(n-96)//24]['key'])
            offset=retime.frame(first if standalone else n)
            for i in range(retime.frame(n),retime.frame(n+24)):
                yield dest/f'{i-offset:03d}.png'
def valid(p):
    if not p.is_file():return False
    try:
        with p.open('rb') as f:
            if f.read(24)!=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>II',3840,2160):return False
            f.seek(-12,2)
            return f.read()==b'\x00\x00\x00\x00IEND\xaeB\x60\x82'
    except OSError:return False
files=list(expected())
bad=[p for p in files if not valid(p)]
print(f'[{scene}] {len(files)-len(bad)}/{len(files)} UHD PNG frames ready')
if bad:
    print('  first missing or incomplete:',bad[0])
    if mode=='resume':
        for p in bad:
            if p.is_file():p.rename(p.with_suffix('.incomplete'))
    sys.exit(3)
PY
}
status=0
for stage in "$@"; do
 case "$stage" in intro|pixel|yard|station|cab|containers|fly|end) ;; *) echo "Unknown scene: $stage" >&2; exit 2;; esac
 if ((check)); then frames "$stage" check || status=1; continue; fi
 if frames "$stage" resume; then continue; else rc=$?; [[ "$rc" == 3 ]] || exit "$rc"; fi
 case "$stage" in
   fly|end) python3 -u "$u/$stage/run.py";;
   *) bash "$u/$stage/run.sh";;
 esac
 frames "$stage" check
done
exit "$status"
