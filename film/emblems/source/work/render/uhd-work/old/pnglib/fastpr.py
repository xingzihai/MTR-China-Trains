"""Lossless RGB export using libdeflate (same PNG format as Pillow)."""
import ctypes as c,zlib,struct
import numpy as np
l=c.CDLL("libdeflate.so.0")
v,s=c.c_void_p,c.c_size_t
l.libdeflate_alloc_compressor.argtypes=[c.c_int];l.libdeflate_alloc_compressor.restype=v
l.libdeflate_zlib_compress.argtypes=[v,v,s,v,s];l.libdeflate_zlib_compress.restype=s
l.libdeflate_zlib_compress_bound.argtypes=[v,s];l.libdeflate_zlib_compress_bound.restype=s
ctx=l.libdeflate_alloc_compressor(1)
assert ctx
raw=np.empty((2160,3840*3+1),'u1');raw[:,0]=1
pixels=raw[:,1:].reshape(2160,3840,3)
encoded=np.empty(l.libdeflate_zlib_compress_bound(ctx,raw.nbytes),'u1')
def chunk(f,t,a):
    f.write(struct.pack('!I',len(a)));f.write(t);f.write(a)
    f.write(struct.pack('!I',zlib.crc32(a,zlib.crc32(t))))
def save(filename,rgb):
    pixels[:,0,:]=rgb[:,0,:]
    np.subtract(rgb[:,1:,:],rgb[:,:-1,:],out=pixels[:,1:,:])
    length=l.libdeflate_zlib_compress(ctx,raw.ctypes.data,raw.nbytes,encoded.ctypes.data,encoded.nbytes)
    assert length
    with open(filename,'wb') as f:
        f.write(bytes.fromhex('89504e470d0a1a0a'))
        chunk(f,b'IHDR',struct.pack('!IIBBBBB',3840,2160,8,2,0,0,0))
        chunk(f,b'IDAT',memoryview(encoded)[:length])
        chunk(f,b'IEND',b'')
def image(path, im):
    if im.mode=='RGB' and im.size==(3840,2160):
        save(path, np.asarray(im))
    else:
        im.save(path,format='PNG',compress_level=1)
