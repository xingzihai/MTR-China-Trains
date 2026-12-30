#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from any directory. Uses a Fabric 1.20.1 client that has already run once.
set -euo pipefail
mc="${MC_INSTANCE:-$HOME/.minecraft/versions/1.20.1-Fabric}"
libraries="${MC_LIBRARIES:-$HOME/.minecraft/libraries}"
zip=$(realpath "$1")
shift
tmp=$(mktemp -d)
cd "$(dirname "$(realpath "$0")")"
cp test.js "$tmp/"
deps="$(python3 - "$mc" "$libraries" <<'PY'
import json,sys
from pathlib import Path
mc,lib=map(Path,sys.argv[1:])
paths=[]
for item in json.loads((mc/(mc.name+'.json')).read_text())['libraries']:
    a,b,c,*_=item['name'].split(':')
    path=lib/a.replace('.','/')/b/c/(b+'-'+c+'.jar')
    if path.exists() and a!='net.minecraft':paths.append(path)
for pattern in ('mods/MTR-fabric-3.2.2-hotfix-1+1.20.1.jar','mods/MTR-NTE-0.5.2+1.20.1.jar','.fabric/remappedJars/minecraft-1.20.1-*/client-intermediary.jar'):
    paths.append(sorted(mc.glob(pattern))[-1])
print(':'.join(map(str,paths)))
PY
)"
export CLASSPATH="$tmp:$deps"
javac -proc:none -d "$tmp" Check.java
cd "$tmp"
java -Xmx2300m -XX:ActiveProcessorCount=4 -Djava.awt.headless=true Check "$zip" "$@"
