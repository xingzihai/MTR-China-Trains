#!/bin/bash
set -eu
cd "$(dirname "$(realpath "$0")")"
exec 9>render.lock
flock -n 9
exec python3 -Bu scenes.py "$@" >>scenes.log 2>&1
