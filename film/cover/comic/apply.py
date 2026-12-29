# SPDX-License-Identifier: AGPL-3.0-only
"""Build Comic at high DPI. Geometry coordinates are two physical samples per 1080p unit.
The original lettering is read directly from the model atlas. The outline shader
does not wash these strokes out with coarse contour and screen filters."""

import ctypes
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

work = Path(__file__).resolve().parent
W, H = 3840, 2160
s = Path("Promo/Prism/source/comic.cpp").read_text()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)


rep("W=1920,H=1080", "W=3840,H=2160")
rep(
    "for(int v=0;v<H;v++){\n  for(int u=0;u<W;u++){\n   U *dst=output+3*(v*W+u);",
    """#pragma omp parallel for schedule(static)
 for(int vi=0;vi<H;vi++){
  for(int ui=0;ui<W;ui++){
   U *dst=output+3*(vi*W+ui);
   float u=ui*.5f-.25f,v=vi*.5f-.25f;""",
)
rep("read(pic+3*(v*W+u))", "read(pic+3*(vi*W+ui))")
rep(
    "x=clamp(x,.0f,float(W-1.01f));y=clamp(y,.0f,float(H-1.01f));",
    "float x0=x,y0=y; x=clamp(x*2.f+.5f,.0f,float(W-1.01f));y=clamp(y*2.f+.5f,.0f,float(H-1.01f));",
)
rep(
    "light(g+4,x,y,1,i,1)+light(g+10,x,y,-1,i,.53f)",
    "light(g+4,x0,y0,1,i,1)+light(g+10,x0,y0,-1,i,.53f)",
)
rep("clamp(a,5,W-6),sy=clamp(b,5,H-6)", "clamp(a,8,W-9),sy=clamp(b,8,H-9)")
rep(
    "abs(lum(s-6)-lum(s+6)),gy=abs(lum(s-6*W)-lum(s+6*W))",
    "abs(lum(s-12)-lum(s+12)),gy=abs(lum(s-12*W)-lum(s+12*W))",
)
rep(
    "(*m!=m[3])||(*m!=m[-3])||(*m!=m[W*3])||(*m!=m[-W*3])",
    "(*m!=m[6])||(*m!=m[-6])||(*m!=m[W*6])||(*m!=m[-W*6])",
)
rep("min(min(u,W-1-u),min(v,H-v-1))", "min(min(u,1919.f-u),min(v,1079.f-v))")
rep("hash(u*4519+v*9575)", "hash(ui*4519+vi*9575)")
rep(
    "if(contour)ink=black;",
    """if(contour)ink=black;
    // Recover the CRH380D nose legend from its own white-on-blue livery.
    // Along the curved shell the letter tops follow a shallow parabola.
    float dy=y-915.f-.00098f*sq(x-2804.f);
    float legend=sm(2672,2683,x)*sm(2935,2924,x)*sm(-11,-4,dy)*sm(49,41,dy);
    if(legend>0.f) {
      float stroke=sm(125,208,l);
      V coat=mix(V{240,169,118},paper,.02f);
      coat=mix(coat,black,screen(u,v,9.85f,.097f)*.42f);
      ink=mix(ink,mix(coat,black,stroke),legend);
    }""",
)
(work / "hd.cpp").write_text(s)
subprocess.run(
    [
        "g++",
        "-O3",
        "-ffast-math",
        "-fPIC",
        "-fopenmp",
        "-shared",
        "-std=c++17",
        "-march=native",
        str(work / "hd.cpp"),
        "-o",
        str(work / "hd.so"),
    ],
    check=True,
)
lib = ctypes.CDLL(str(work / "hd.so"))
ptr = np.ctypeslib.ndpointer(dtype="u1", flags="C_CONTIGUOUS")
lib.draw.argtypes = [
    ptr,
    ptr,
    ptr,
    np.ctypeslib.ndpointer(dtype="float32", flags="C_CONTIGUOUS"),
    ctypes.c_int,
    ctypes.c_int,
]
lib.draw.restype = None
raw = np.fromfile(work / "raw.rgb", "u1")
mat = np.fromfile(work / "matte.dat", "u1")
guide = np.fromfile(work / "guide.dat", "f")
assert raw.shape == (W * H * 3,) and mat.shape == (W * H,) and guide.shape == (16,)
output = np.empty((H, W, 3), "u1")
lib.draw(output, raw, mat, guide, 131, 0)
Image.fromarray(output).save(work / "comic.png", compress_level=2)
