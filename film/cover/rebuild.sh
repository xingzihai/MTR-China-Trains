#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Run from a checkout with all three series built. Keep camera caches away from the source.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
cd "$src/../.."
for tool in python3 g++ ffmpeg sha256sum; do
    command -v "$tool" >/dev/null || { echo "找不到 $tool" >&2; exit 2; }
done
for series in Rail Metro Urban; do
    if [[ ! -r "Fine/$series/gallery/catalog.js" || ! -r "Fine/$series/pack/assets/mtr/mtr_custom_resources.json" ]]; then
        echo "还没有 $series 的模型和编组表。请先在仓库根目录运行 python3 -B build.py。" >&2
        exit 2
    fi
done
for font in opentype/noto/NotoSansCJK-Bold.ttc opentype/urw-base35/NimbusSansNarrow-Bold.otf \
    truetype/dejavu/{DejaVuSans-Bold.ttf,DejaVuSansMono-Bold.ttf,DejaVuSansCondensed-BoldOblique.ttf}; do
    [[ -r "/usr/share/fonts/$font" ]] || { echo "缺少字体 /usr/share/fonts/$font" >&2; exit 2; }
done
d="$(mktemp -d "${TMPDIR:-/tmp}/prism-cover-XXXXXXXX")"
d="$(cd "$d" && pwd)"
printf '工作目录 %s\n' "$d"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=3 OMP_NUM_THREADS=3 POSTER_SCALE=2 ZOOM=3
mkdir -p "$d"/{ink,comic,blue}
for panel in ink comic blue; do cp "$src/$panel/"*.py "$d/$panel/"; done
cp "$src/project.py" "$d/"
# The historical renderer loads a panorama next to its own code. Generate the
# same seeded panorama in the scratch directory, leaving the checkout untouched.
cp Promo/Velocity/source/make.py "$d/"
python3 "$d/make.py"
export PRISM_COVER_SKY="$d/sky.png"
python3 "$d/ink/vehicle4k.py"
python3 "$d/ink/ink4k.py"
python3 "$d/blue/blue.py"
python3 "$d/comic/comic_uhd.py"
python3 "$d/comic/apply.py"
python3 "$d/project.py"
ffmpeg -v error -nostdin -i "$d/cover.png" -frames:v 1 -pix_fmt yuvj444p -q:v 1 "$d/cover.jpg"
sha256sum "$d/cover.png" "$d/cover.jpg"
