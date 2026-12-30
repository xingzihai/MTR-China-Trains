# SPDX-License-Identifier: AGPL-3.0-only
"""Cab-only CRH5A side emblem. Reuse the existing wing and type artwork.

The type has a deeper ink and a wider setting than the blue fan on 5057.
The separate 0616 white-on-charcoal tile and the passenger cars are untouched.
"""
import hashlib
import io
from PIL import Image
import numpy as np

_BOX = (1878,3045,2148,3158)
_PIN = '9823467fa5e5fbf96d975756b0947359e221df0501a1918a6d37783e3e3650d7'

def retouch(tile):
    if hashlib.sha256(tile.tobytes()).hexdigest() != _PIN:
        raise ValueError('Unexpected CRH5A side emblem in speed4.png')
    pixels = np.array(tile)
    paint = pixels[:,:1,:3].astype(np.float64)
    # Isolate the fully antialiased ink coverage from the unprinted shoulder.
    coverage = np.clip((paint[:,:,0]-pixels[:,:,0])/(paint[:,:,0]-22),0.,1.)
    rgb = np.broadcast_to(paint, pixels[:,:,:3].shape).copy()
    for u,v,left,right,ink in ((7,112,8,96,(35,85,153)), (123,263,104,263,(24,34,47))):
        mask = Image.fromarray(np.rint(coverage[:,u:v]*255).astype('uint8'))
        mask = mask.resize((right-left,tile.height),Image.Resampling.LANCZOS)
        a = np.asarray(mask,dtype='float64')[:,:,None]/255.
        rgb[:,left:right] = (1-a)*paint+a*np.array(ink)
    pixels[:,:,:3] = np.rint(rgb).astype('uint8')
    return Image.fromarray(pixels)

def apply(vs,read,write):
    path = 'assets/mtr/cnrail/speed4.png'
    with Image.open(io.BytesIO(read(path))) as source:
        im = source.convert('RGBA')
    im.paste(retouch(im.crop(_BOX)),_BOX[:2])
    out = io.BytesIO()
    im.save(out,format='PNG',compress_level=3)
    write(path,out.getvalue())
    return {'CRH5A two-colour side emblem':1}
