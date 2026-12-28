#!/usr/bin/env bash
# 在已有万象渲染中间文件和 Python 依赖的本地工作区运行。会替换 Review 的各份输出。
# PRISM_TMP、SHIFT_TMP、VELOCITY_TMP 指向原工程的画面、场景和车型缓存。
set -euo pipefail
cd "$(dirname "$0")/../../../.."
review=Promo/Prism/Review
src="$review/source"
export PYTHONPATH="Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=3
export PRISM_TMP="${PRISM_TMP:-/tmp/prism}" SHIFT_TMP="${SHIFT_TMP:-/tmp/shift}" VELOCITY_TMP="${VELOCITY_TMP:-/tmp/speed}"
export TRIAL_TMP="${TRIAL_TMP:-/tmp/prism-firstwatch}"
export SILVER_TMP="$TRIAL_TMP/silver" SURGE_TMP="$TRIAL_TMP/surge" IGNITE_TMP="$TRIAL_TMP/ignite"
export SCENIC_TMP="$TRIAL_TMP/scenic" YARDCITY_TMP="$TRIAL_TMP/yardcity" PLATFORM_TMP="$TRIAL_TMP/platform"
export RAIN_CITY_TMP="$TRIAL_TMP/raincity" WASH_TMP="$TRIAL_TMP/wash"
mkdir -p "$TRIAL_TMP"
for plate in "$PRISM_TMP/segments/table.mp4" "$PRISM_TMP/comic/all.mp4" "$PRISM_TMP/mirror/night.mp4" "$SHIFT_TMP/depot/all.mp4" "$VELOCITY_TMP/frames" Promo/Prism/Prism-48.mp4; do
  if ! test -e "$plate"; then echo "缺少万象原工程素材 $plate" >&2; exit 1; fi
done
python3 "$src/theme.py"
python3 "$src/deliver.py" B
python3 "$src/voyage.py"
python3 "$src/theme.py" music
python3 "$src/voyage.py" music
python3 "$src/ignite.py"
python3 "$src/ignite.py" assemble music
python3 "$src/silver_sky.py"
python3 "$src/silver.py"
python3 "$src/silver.py" all
python3 "$src/district.py" short all
python3 "$src/draft.py" short-pixel short-trace all-pixel all-trace
python3 "$src/wash_sz.py"
python3 "$src/wash.py"
python3 "$src/mountains.py"
for shot in scenic yardcity platform_city raincity nightcity cargocity surge_station surge fly express; do
  python3 "$src/$shot.py"
done
python3 "$src/journey.py" C D C-music D-music
python3 "$src/cityguide.py"
python3 "$src/compare.py"
python3 "$src/previews.py"
{
  python3 "$src/verify.py"
  python3 "$src/verify.py" D
  python3 "$src/check_music.py"
} > "$src/verification.txt"
(cd "$review" && sha256sum Prism-*.mp4 > SHA256SUMS.txt && sha256sum -c SHA256SUMS.txt)
