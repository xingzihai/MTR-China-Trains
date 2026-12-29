#!/usr/bin/env bash
# Offline, read-only. Reuse the three release-specific validators with a single
# shared set of MTR objects. The temporary class files never enter Minecraft.
set -eu
if [ "$#" != 1 ] && { [ "$#" != 2 ] || [ "$2" != --subset ]; }; then
    printf 'Usage: %s ChinaTrains-All-MTR4-1.21.4.zip [--subset]\n' "$0" >&2
    exit 2
fi
exec python3 -B - "$0" "$@" <<'PY'
import json, os, subprocess, sys, tempfile
from pathlib import Path

here = Path(sys.argv[1]).resolve().parent
target = Path(sys.argv[2]).resolve(strict=True)
if not os.getenv("MTR_PROFILE"):
    sys.exit("Set MTR_PROFILE to the installed 1.21.4 instance directory.")
profile = Path(os.environ["MTR_PROFILE"]).expanduser().resolve()
config = json.loads((profile / (profile.name + ".json")).read_text())
paths = [next(profile.glob(".fabric/remappedJars/minecraft-1.21.4-*/client-intermediary.jar"))]
for lib in config["libraries"]:
    parts = lib["name"].split(":")
    if len(parts) == 3:
        group, name, version = parts
        path = profile.parents[1] / "libraries" / group.replace(".", "/") / name / version / f"{name}-{version}.jar"
        if path.is_file():
            paths.append(path)
paths.append((profile / "mods/MTR-fabric-4.1.0-beta.2+1.21.4.jar").resolve(strict=True))

with tempfile.TemporaryDirectory(prefix="mtr-check-all-") as folder:
    tmp = Path(folder)
    java = [here / "CheckAll.java"]
    for project in ("Rail", "Metro", "Urban"):
        original = here.parents[1] / project / "tools/CheckMTR.java"
        renamed = "Check" + project
        src = tmp / (renamed + ".java")
        src.write_text(original.read_text(encoding="utf8").replace("CheckMTR", renamed), encoding="utf8")
        java.append(src)
    cp = os.pathsep.join(map(str, [tmp, *paths]))
    subprocess.run(["javac","-proc:none","-encoding","UTF-8","-cp",cp,"-d",tmp,*java], cwd=tmp, check=True)
    jvm = ["java","-Xmx"+os.getenv("MTR_CHECK_HEAP","5g"),"-XX:ActiveProcessorCount="+os.getenv("MTR_CHECK_CPUS","2"),
           "-Djava.awt.headless=true","-Dlog4j2.statusLoggerLevel=OFF","-cp",cp]
    sys.exit(subprocess.run([*jvm,"CheckAll",target,*sys.argv[3:]], cwd=tmp).returncode)
PY
