# SPDX-License-Identifier: AGPL-3.0-only
"""Narrow the stair-step side numerals of Hong Kong Tramways 120.

HK Tramways official photo, p. 2, 11 July 2024. The restored descending
numerals sit on the end pillar, below the upper deck side windows.
https://www.hktramways.com/media/files/press-releases/0711_CN_Press%20Release_120A.pdf#page=2
"""
import numpy as np


def _pillar(raw):
    h, sep, tail = raw.partition(b'\nvt ')
    prefix, *lines = h.split(b'\nv ')
    p = np.array([s.split() for s in lines], dtype=float)
    x,y,z=p.T
    ids=np.flatnonzero((abs(abs(x)-.99677782)<.00001)&(y>3.19)&(y<3.72)&
                       (abs(z)>2.88)&(abs(z)<3.61))
    if len(ids)!=24:
        raise ValueError('Unexpected HK Tramways 120 number mesh')
    # Match the narrow three-step arrangement. Keep the outside edge
    # inside the end post, back from the curved glass at either end.
    for i in ids:
        j=round((3.50166554-abs(z[i]))/.25463014)
        old=3.50166554-.25463014*j
        zz=3.938-.096*j+(.059 if abs(z[i])>old else -.059)
        yy=3.642-.187*j+(.086 if y[i]>3.61-.15*j else -.086)
        # Follow the curved end return instead of floating above it.
        xx=np.interp(zz,[3.85253,3.92744,3.99143,4.04451],
                         [.9905,.98709,.97686,.95981])+.0075
        lines[i]=b'%.8f %.8f %.8f'%(np.copysign(xx,x[i]),yy,np.copysign(zz,z[i]))
    return b'\nv '.join([prefix,*lines])+sep+tail


def apply(vs,read,write):
    path='assets/mtr/cnurban/hkt_single.obj'
    write(path,_pillar(read(path)))
    return 'hkt: narrow side numerals on both corner pillars'
