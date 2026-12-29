# SPDX-License-Identifier: AGPL-3.0-only
"""Original 'trace' camera and projector, with a supersampled framebuffer."""

import os
import subprocess as sp
import sys
from pathlib import Path

from PIL import Image

root = Path.cwd()
d = Path(__file__).resolve().parent
v = root / "Promo/Velocity/source"
sh = root / "Promo/Shift/source"
p = root / "Promo/Prism/source"
os.environ.update(OMP_NUM_THREADS="2", LP_NUM_THREADS="2", VELOCITY_TMP=str(d), SHIFT_TMP=str(d))
S = int(os.getenv("ZOOM", "3"))
tr = d / str(S)
tr.mkdir(exist_ok=True)
os.environ["VELOCITY_TMP"] = str(tr)


def loadcode(file, text, scope):
    exec(compile(text, str(file), "exec"), scope)


def camera():
    file = v / "vehicle.py"
    s = (
        file.read_text()
        .replace("W,H=1920,1080", f"W,H={1920 * S},{1080 * S}")
        .replace("2*f/W", "2*f/1920.")
        .replace("2*f/H", "2*f/1080.")
        .replace("114/H", "114/1080.")
    )
    sys.argv = [str(file), "Metro", "sh11"]
    loadcode(file, s, dict(__name__="camera", __file__=str(file)))


def lens():
    file = sh / "buildlens.py"
    s = file.read_text().split("(D/'lens.cpp').write")[0]
    scope = dict(__name__="lens", __file__=str(file))
    loadcode(file, s, scope)
    code = scope["s"]

    def replace(x, y):
        nonlocal code
        assert x in code, x
        code = code.replace(x, y)

    replace("constexpr int W=1920,H=1080;", f"constexpr int S={S},W=1920*S,H=1080*S;")
    replace("float u=(i-959.5f)/focus;", "float u=((i+.5f)/S-960.f)/focus;")
    replace("float pY=(596.5f-j)/focus", "float jj=(j+.5f)/S-.5f;float pY=(596.5f-jj)/focus")
    replace("(j-540)", "(jj-540)")
    replace("(j-597)", "(jj-597)")
    replace(")),0,H-1);", ")),0,1079);")
    replace("int idx=(j*W+i)*4;", "float ii=(i+.5f)/S-.5f; int idx=(j*W+i)*4;")
    replace("(i-960.f)", "(ii-960.f)")
    replace("int ix=(i+worldOffset)", "int ix=(i/S+worldOffset)")
    replace("length && j>597", "length && jj>597")
    replace("mode==6 && i>0 && i<W-1 && j>0 && j<H-1", "mode==6 && i>=S && i<W-S && j>=S && j<H-S")
    replace("float qx=i+.187f*(j-520)", "float qx=ii+.187f*(jj-520)")
    replace("{-4,4,-4*W,4*W}", "{-4*S,4*S,-4*W*S,4*W*S}")
    replace(
        "float k=fmod((i+metres*26.f),48.f),h=j%48;",
        "float k=fmod((ii+metres*26.f),48.f),h=fmod(jj+.5f,48.f);",
    )
    replace("if(j>690 && j<1060", "if(jj>690 && jj<1060")
    replace("(596.5f-j)", "(596.5f-jj)")
    replace("if(j>835", "if(jj>835")
    # Sample the illuminated destination pixels from the same train texture.
    replace(
        "float attr=sat(z*.007f);",
        """float led=sat((ii-772)*.17f)*sat((859-ii)*.18f)*sat((jj-345)*.21f)*sat((378-jj)*.22f);
      float lit_text=sat((float(q[1])-67.f)/164.f);
      float attr=sat(z*.007f);""",
    )
    replace(
        "trace=trace+V{255,66,26}",
        """trace=mix(trace,V{15,41,65}+color*.16f+ice*(grid+fine),led*.83f);
      trace=trace+V{173,213,218}*(lit_text*led*1.20f);
      trace=trace+V{255,66,26}""",
    )
    (tr / "lens.cpp").write_text(code)
    (tr / "glass.cpp").write_text(
        (p / "glass.cpp")
        .read_text()
        .replace("W=1920,H=1080", f"W={S * 1920},H={S * 1080}")
        .replace("1918.99f", "W-1.01f")
        .replace("1078.99f", "H-1.01f")
    )
    for key in ["lens", "glass"]:
        sp.run(
            "g++ -O3 -march=native -ffast-math -fopenmp -shared -std=c++17 -fPIC".split()
            + [tr / (key + ".cpp"), "-o", tr / (key + ".so")],
            check=True,
        )


def capture():
    # Recover the historical timebase from the saved speed metadata. This ensures
    # the moving grid, lighting and shutter are in the same place at frame 505.
    import types

    env = vars(types.ModuleType("trace"))
    env.update(__file__=str(v / "cut.py"), S=S, tr=tr)
    a = (v / "cut.py").read_text()
    a = a[: a.index("def mark(")]
    a = a.replace(
        "assert len(catalog)==154",
        "catalog={k:c for k,c in catalog.items() if 'note2' in c};assert len(catalog)==154",
    )
    a = a.replace("W,H=1920,1080", "W,H=1920*S,1080*S").replace(
        "str(tmp/'frame.so')", "str(tmp/'lens.so')"
    )
    a = a.replace("src/'sky.png'", "Path(os.environ['PRISM_COVER_SKY'])")
    loadcode(v / "cut.py", a, env)

    def part(file, start, end):
        t = file.read_text()
        return t[t.index(start) : t.index(end, t.index(start))]

    b = part(sh / "timeline.py", "def detail(", "def csvs")
    b += "\nD=tr\nP=tr\ncv.scale(S,S)\n"
    b += part(sh / "travel.py", "lens=ct.", "def gradient(")
    b += part(sh / "travel.py", "def frame(", "def optic(")
    b += part(sh / "finish.py", "ICE=", "def mast(")
    b += part(p / "prism.py", "stub=ct.", "def cap(").replace(
        "z,r,x,y,alpha,nt", "z,r,(x+.5)*S-.5,(y+.5)*S-.5,alpha,nt"
    )
    b += part(p / "prism.py", "def scanner(", "def doors(")
    b += part(p / "prism.py", "def local_scene(", " if name=='alps':\n  optic(")
    b = b.replace("travel.frame(k,d,", "frame(k,d,")
    loadcode(p / "prism.py", b, env)
    assert env["detail"]("short", 505)[0] == "sh11"
    env["local_scene"]("short", "trace", 505, 25, 96)
    pix = env["pix"]
    Image.fromarray(pix[:, :, 2::-1]).save(d / "blue.png", compress_level=2)
    print("Captured", env["detail"]("short", 505), pix.shape)


if __name__ == "__main__":
    camera()
    lens()
    capture()
