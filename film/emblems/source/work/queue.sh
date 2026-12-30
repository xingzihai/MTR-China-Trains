#!/bin/bash
set -euo pipefail
w="$(dirname "$(realpath "$0")")"
source "$w/env.sh"
cd "$UHD"
python3 - <<'PY'
import os, moderngl as gl
gpu=gl.create_standalone_context(backend='egl').info['GL_RENDERER']
print(gpu,os.sched_getaffinity(0))
assert 'Intel' in gpu and len(os.sched_getaffinity(0))>=4
PY
runone(){
 case "$1" in
  cards) (cd cards && python3 -u words.py "$MTR_ROOT/MTR-China-Trains" && python3 -u restore.py "$MTR_ROOT/MTR-China-Trains");;
  coast|street|local|ink|silverplus|silver|freight|cross) bash old/run_a.sh "$1";;
  seasons|bridge|rain|blue|race|dash) bash old/run_b.sh "$1";;
  intro|pixel|yard|station|cab|containers|fly|end) bash run_top.sh "$1";;
  trial) python3 -u master.py intro && python3 -u join.py --trial && python3 -u package.py --trial;;
  encode) python3 -u master.py ready;;
  *) echo "unknown scene" >&2;return 1;;
 esac
}
if [[ $# == 0 ]]; then set -- coast intro trial cards street pixel local ink seasons bridge rain yard station cab blue freight containers cross silverplus silver dash race fly end;fi
failed=0
for s in "$@";do
 echo "$(date +%T) RUN $s" | tee -a "$w/timing"
 if runone "$s" >"$w/logs/$s.log" 2>&1; then
 echo "$(date +%T) OK $s" | tee -a "$w/timing"
 else
 echo "$(date +%T) FAIL $s"|tee -a "$w/timing"
 tail -c 460 "$w/logs/$s.log";failed=1
 fi
done
exit "$failed"
