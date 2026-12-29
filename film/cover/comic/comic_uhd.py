# SPDX-License-Identifier: AGPL-3.0-only
"""PRISM original film cover. Render short 131 at 2x, using the actual train body lettering in original poster coordinates."""

import os
import sys
import time
import types
from pathlib import Path

import numpy as np

work = Path(__file__).resolve().parent
src = Path("Promo/Prism/source").resolve()
race_source = Path("Promo/Shift/source/race.py").resolve()
os.environ.update(
    SHIFT_TMP=str(work),
    PRISM_TMP=str(work),
    LP_NUM_THREADS="3",
    MESA_SHADER_CACHE_DISABLE="true",
    PYTHONDONTWRITEBYTECODE="1",
)
W, H = 3840, 2160
idx = 131
scale = 2


def load(name, filename, code):
    m = types.ModuleType(name)
    m.__file__ = str(filename)
    sys.modules[name] = m
    exec(compile(code, str(filename), "exec"), vars(m))
    return m


t0 = time.perf_counter()


def timed(*args):
    print(round(time.perf_counter() - t0, 2), *args, flush=True)


code = race_source.read_text().split(" def jpeg(frame,i):")[0] + " return render(131)\n"
code = code.replace("vsrc/'sky.png'", "Path(os.environ['PRISM_COVER_SKY'])")
race = load("race", race_source, code)
data, key = race.run("short", W, 4, "still")
assert key == "crh380d"
timed("lit", key)
rgb = np.frombuffer(data, "u1").reshape(H, W, 3)[::-1].copy()
(work / "raw.rgb").write_bytes(rgb.tobytes())
source = src / "comic.py"
s = (
    source.read_text()
    .split("def compile_code():")[0]
    .replace("import av\n", "")
    .replace("from av.video.reformatter import Colorspace", "")
    .replace("W,H=1920,1080", "W,H=3840,2160")
)
comic = load("comic", source, s)
matte, guide = comic.matte("short", idx)
(work / "matte.dat").write_bytes(matte.tobytes())
(work / "guide.dat").write_bytes(guide.tobytes())
timed("mask", guide)
