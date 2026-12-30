from pathlib import Path
import os,ctypes as ct,subprocess as sp,tempfile

@functools.lru_cache(maxsize=1)
def _native():
    src=Path(__file__).resolve().with_name('blend.cpp')
    if not src.exists():return None
    try:
        with tempfile.TemporaryDirectory(dir=src.parent) as td:
            so=Path(td)/'endtype.so'
            sp.run(['g++','-std=c++17','-O3','-fPIC','-mssse3','-shared',str(src),'-o',str(so)],check=True)
            blend=ct.CDLL(str(so)).render24
            blend.argtypes=[ct.c_void_p]*3
            blend.restype=None
            return blend
    except (OSError,sp.CalledProcessError):
        return None

@functools.lru_cache(maxsize=1)
def _graphic(index):
    global cv
    pix=np.zeros((2160,3840,4),dtype='u1')
    info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kRGBA_8888_ColorType,
                           sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,pix)
    cv=surface.getCanvas()
    cv.scale(2.,2.)
    finale(index-212,384-212)
    cv=None
    return pix

def apply(rgb,i):
    """Overlay the original 170-consist credit timing on an upright RGB24 frame."""
    if i<=212:return rgb
    if not (rgb.dtype==np.uint8 and rgb.shape==(2160,3840,3)):
        raise ValueError('Expected an upright UHD RGB24 frame')
    rgb=np.ascontiguousarray(rgb)
    # Text and light hold from frame 227 until the 13-frame final fade.
    pix=_graphic(227 if 227<=i<=370 else i)
    out=np.empty_like(rgb)
    blend=_native()
    if blend:
        blend(rgb.ctypes.data,pix.ctypes.data,out.ctypes.data)
    else:
        for y in range(0,2160,64):
            span=slice(y,y+64)
            m=pix[span]
            bg=rgb[span].astype('uint16')*(255-m[...,3:4])+128
            out[span]=m[...,:3]+((bg+(bg>>8))>>8)
    return out
