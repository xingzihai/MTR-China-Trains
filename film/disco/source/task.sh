#!/bin/bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/work"
export OMP_WAIT_POLICY=PASSIVE
source env.sh
for name in "$@";do
 bash queue.sh "$name"
 touch "logs/$name.ok"
done
