# SPDX-License-Identifier: AGPL-3.0-only
"""Double-resolution source frame of PRISM's original watercolor, short / 84."""

import os
import sys
from pathlib import Path

from PIL import ImageDraw

here = Path(__file__).resolve().parent
os.environ.update(PRISM_TMP=str(here.parent), VELOCITY_TMP=str(here))
src = Path("Promo/Prism/source")
S = 2
cpp = (src / "ink.cpp").read_text()


def patch(a, b):
    global cpp
    assert a in cpp, a
    cpp = cpp.replace(a, b)


# Keep camera and motion math in original film coordinates.
patch("W=1920,H=1080,M=3400,B=620", "S=2,W=1920*S,H=1080*S,M=3400,B=620")
patch("float fx=(i-871)", "float fx=((i+.5f)/S-.5f-871)")
patch("float fy=(i-512-lift)", "float fy=((i+.5f)/S-.5f-512-lift)")
patch("int iy=clamp(int(fy),1,H-2);", "float va=(fy+.5f)*S-.5f; int iy=clamp(int(va),1,H-2);")
patch("float dy=fy-iy;", "float dy=va-iy;float y0=(y+.5f)/S-.5f;")
patch(
    "float thread=sin(y*.15f+t*2.75f)*.91f+.28f*sin(y*.57f+t)+.61f*sin(y*1.778f+3*t);",
    "float thread=sin(y0*.15f+t*2.75f)*.91f+.28f*sin(y0*.57f+t)+.61f*sin(y0*1.778f+3*t);",
)
patch(
    "float wave=sinf(y*2.473f+t*3.2f)+.5f*cosf(y*5.01f-t*4.f);",
    "float wave=sinf(y0*2.473f+t*3.2f)+.5f*cosf(y0*5.01f-t*4.f);",
)
patch("int ix=clamp(int(fx),1,W-2);", "float ua=(fx+.5f)*S-.5f;int ix=clamp(int(ua),1,W-2);")
patch("float dx=fx-ix;", "float dx=ua-ix;float x0=(x+.5f)/S-.5f;")
patch("sq((x-880)", "sq((x0-880)")
patch("(f-g)*dy)", "(f-g)*(fy-int(fy)))")
patch("if(y<430 && birds[idx])", "if(y<430*S && birds[idx])")
patch("if(iy>=580&&iy<758)", "if(iy>=580*S&&iy<758*S)")
patch("int xx=ix-int(68+run*194);", "int xx=ix-S*int(68+run*194);")
patch("xx<264)", "xx<264*S)")
patch("int ai=(iy-580)*264+xx;", "int ai=(iy-580*S)*264*S+xx;")
patch("gloss((x-822)/521.f)-.091f*sq((y-508)/520.f)", "gloss((x0-822)/521.f)-.091f*sq((y0-508)/520.f)")
patch("(x-y*.14f)", "(x0-y0*.14f)")
patch("sq(y-490.f)", "sq(y0-490.f)")
patch(
    "for(int j=max(0,int(y-rad-2))",
    "x=(x+.5f)*S-.5f;y=(y+.5f)*S-.5f;rad*=S;sm*=S;for(int j=max(0,int(y-rad-2))",
)
patch("(rad*.78f-dist)*.62f", "(rad*.78f-dist)*.62f/S")
# Retain original physical line thickness across body color transitions.
patch("{-4,4,-4*W,4*W,-8,8,-8*W,8*W}", "{-8,8,-8*W,8*W,-16,16,-16*W,16*W}")
patch("abs(s)==8||abs(s)==8*W", "abs(s)==16||abs(s)==16*W")
# Keep the ink outline on the outside of the locomotive's own lettering.
patch(
    "  if(l>115) dye=",
    """  if((x>1254 && x<1469 && y>977 && y<1072) || (x>1201 && x<1528 && y>1087 && y<1166)){
    float letter=smooth((min(a.g,a.b)-64.f)/130.f);
    border*=1.-.88f*letter;
  }
  if(l>115) dye=""",
)
(here / "ink.cpp").write_text(cpp)
# Use the historical paper RNG stream and hold all karst positions fixed.
png = (src / "ink.py").read_text()
png = png.replace("W=1920;H=1080;", "W=1920*2;H=1080*2;")
png = png.replace("noise(W,H,W,H)", "noise(W,H,W//2,H//2)").replace(
    "noise(W,H,101,H)", "noise(W,H,101,H//2)"
)
png = png.replace("x=u(0,W);y=u(0,H)", "x=u(0,W/2);y=u(0,H/2)")


# Rasterize each bird and every brush stroke on the skiff directly in output pixels.
class DoubleDraw:
    def __init__(self, im):
        self.draw = ImageDraw.Draw(im)

    def line(self, p, v, w=1, joint=None):
        self.draw.line([(round(2 * x), round(2 * y)) for x, y in p], v, 2 * w, joint=joint)

    def polygon(self, p, v):
        self.draw.polygon([(round(2 * x), round(2 * y)) for x, y in p], v)

    def ellipse(self, p, v):
        self.draw.ellipse(tuple(2 * x for x in p), v)


png = png.replace("d=ImageDraw.Draw(g)", "d=DoubleDraw(g)")
png = png.replace("(264,178));d=ImageDraw.Draw(m)", "(528,356));d=DoubleDraw(m)")
png = png.replace("(W,430),0);d=ImageDraw.Draw(im)", "(W,860),0);d=DoubleDraw(im)")
png = png.replace("[(round(x+a*xx),round(y+a*yy))for xx,yy in pts]", "[(x+a*xx,y+a*yy)for xx,yy in pts]")
png = png.replace(
    "im.save(tmp/f'{version}{i:03}.jpg',quality=96,subsampling=0)",
    "im.save(tmp/'ink.png',compress_level=2)",
)
sys.argv = ["ink.py", "short", "84"]
exec(
    compile(png, str(here / "ink.py"), "exec"),
    dict(DoubleDraw=DoubleDraw, __file__=str(here / "ink.py"), __name__="__main__"),
)
