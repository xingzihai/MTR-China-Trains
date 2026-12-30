#!/bin/bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/work"
source env.sh
cd "$UHD"
exec >>"$here/complete.log" 2>&1
test -w /dev/dri/renderD128
exec 8>"$here/complete.lock"
flock -n 8
echo "$(date) start $*"
if [[ "${1:-}" != "check" ]];then
 python3 -Bu windows.py
 python3 -Bu confirm.py
 python3 -Bu join.py
 python3 -Bu package.py 2>&1 | tee package.log
fi
python3 -Bu join.py verify |tee verified.log
python3 -Bu qc.py full
python3 -Bu motion.py "$(python3 -B -c 'from package import filename;print(filename)')" >motion.tsv
python3 -Bu coverage.py
python3 -Bu confirm.py media
python3 -Bu preview.py
python3 -Bu contact.py
echo "$(date) COMPLETED"
