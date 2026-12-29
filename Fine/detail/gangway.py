"""Textures for MTR's native extensible gangway geometry."""
# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image,ImageDraw
import numpy as np
from .parts import material,screws


def write(folder,rail=False):
    names=('exterior','side','roof','floor') if rail else ('bellows','lining','ceiling','tread')
    y,x=np.mgrid[0:256,0:256]
    for i,name in enumerate(names):
        base=(('292f34','72797d','a09f98','727980') if rail else
              ('292f34','a4a8ab','c7ccc6','797f86'))[i]
        src=material(base,'rubber' if i<2 else 'metal',256,256,.46 if i!=3 else .81)
        values=np.array(src,dtype='f')
        if i<3:
            t=(x%32+.5)/32.
            folds=.73-.36*np.cos(2*np.pi*t)+.17*np.sin(4*np.pi*t)
            folds+=.167*np.exp(-((t-.661)/.075)**2)
            if i==0:
                values*=folds[:,:,None]
            else:
                values*=.762+.24*folds[:,:,None]
            for k in [3,83,171,251]:
                values[k:k+2]*=.77
                values[k+2:k+3]*=1.12
        else:
            # Repeatable raised lozenge tread on the sliding bridge plate.
            u,v=(x+y)%24-11.5,(x-y)%24-11.5
            lozenge=np.minimum(np.abs(u)*.405+abs(v),abs(u-12)*.405+abs(v-12))
            values*=1.+(.286*np.exp(-((lozenge-3)/1.4)**2)-
                          .23*np.exp(-((lozenge-5)/1.8)**2))[:,:,None]
        im=Image.fromarray(values.round().clip(0,255).astype('uint8'))
        d=ImageDraw.Draw(im)
        if i>0:
            for k in (3,252):
                d.line((k,0,k,255),fill='#5a6369',width=5)
                d.line((k+1,0,k+1,255),fill='#b8bdbd',width=1)
            if i==3:
                for k in (9,246):
                    d.line((0,k,255,k),fill='#dfad45',width=5)
            screws(d,[(a,b) for a in (4,251) for b in (22,70,118,166,214)],2)
        im.save(folder/(name+'.png'))
