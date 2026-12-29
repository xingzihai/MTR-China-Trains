# SPDX-License-Identifier: AGPL-3.0-only
"""Re-run poster.py at UHD using the three plates from the original Prism short."""

import csv
import functools  # noqa: F401 - used by cached font helpers from cut.py
import os
from pathlib import Path

import skia as sk

here = Path(__file__).resolve().parent
root = Path.cwd() / "Promo"
p = root / "Prism/source"
v = root / "Velocity/source"
s = root / "Shift/source"
W, H = 1920, 1080
ratio = int(os.getenv("POSTER_SCALE", "2"))
surf = sk.Surface(W * ratio, H * ratio)
cv = surf.getCanvas()
cv.scale(ratio, ratio)


def fragment(file, begin, end):
    text = file.read_text()
    i = text.index(begin)
    j = text.index(end, i)
    return text[i:j]


def add(file, begin, end):
    exec(compile(fragment(file, begin, end), str(file), "exec"), globals())


add(v / "cut.py", "F='#F8FAFF'", "def mark(")
add(s / "finish.py", "ICE='#56F6FF'", "def mast(")
add(s / "finish.py", "def wordmark(", "def open_title(")


def plate(name):
    obj = sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(here / name / (name + ".png"))))
    assert obj.width() >= 3840 and obj.height() >= 2160
    return obj


def save():
    img = surf.makeImageSnapshot()
    fn = here / "cover.png"
    img.save(str(fn), sk.kPNG)
    print(fn, img.width(), img.height())


with (root.parent / "film/edit/170.tsv").open(encoding="utf-8-sig") as handle:
    table = list(csv.DictReader(handle, delimiter="\t"))
assert len(table) == len({r["key"] for r in table}) == 170
body = fragment(p / "poster.py", " box(0,0,W,H,SHADE)", " save(root/")
assert body.count("154 款编组") == 1
body = body.replace("154 款编组", str(len(table)) + " 款编组")
code = (
    """def poster():
 ink=plate('ink')
 blueprint=plate('blue')
 comic=plate('comic')
"""
    + body
    + " save()\n"
)
exec(compile(code, str(p / "poster.py"), "exec"), globals())
if __name__ == "__main__":
    poster()
