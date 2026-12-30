#!/bin/bash
set -euo pipefail
w="$(dirname "$(realpath "$0")")"
source "$w/env.sh"
cd "$UHD"
exec 8>"$w/finishing.lock"
flock -n 8
if [[ ${1:-} = "auto" ]]; then
 while ! grep -q " OK cards" "$w/timing";do sleep 10;done
 while :;do
  date;python3 -u master.py ready |tee -a precision-encode.log
  python3 -u windows.py --partial > "$w/partial-rates.log"
  donecount=$(find work -name '????.hevc'|wc -l)
  echo "$(date +%T) $donecount/194 GOP encoded"
  if ((donecount==194));then break;fi
  if ! kill -0 $(cat "$w/pids") 2>/dev/null;then echo "Waiting for incomplete scenes";exit 2;fi
  sleep 65
 done
fi
if [[ ${1:-} != "qa" ]];then
 bash run_top.sh --check
 bash old/run_a.sh --check
 bash old/run_b.sh --check
 python3 "$w/apply_qps.py"
 python3 -u master.py all | tee -a precision-encode.log
 python3 windows.py | tee rates.log
 python3 join.py
 python3 -u package.py 2>&1 | tee package.log
fi
python3 join.py verify | tee verified.log
python3 qc.py full | tee readback.log
python3 motion.py "$(python3 -c 'from package import filename;print(filename)')" >motion.tsv
python3 coverage.py | tee coverage.log
python3 preview.py
python3 contact.py
