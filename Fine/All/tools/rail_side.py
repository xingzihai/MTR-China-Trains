# SPDX-License-Identifier: AGPL-3.0-only
"""Replace just the existing China Railways insignia on verified print islands.

Coordinates are locked to the Precision v1.3.0 texels. The 25G/25K train
destination tiles deliberately do not appear here, despite their use of
the same space in older packs. Keep the weathering and type of each strip.
"""
from collections import defaultdict
from functools import lru_cache
import io
import hashlib
import numpy as np
from PIL import Image
from rail_official import contours

# Atlas, exemplar, exact crop (right and lower exclusive), compensated width
# and height of the original print in texels and pre-edit pixel digest.
_PATCH = (
    ('mainline.png', '25b', (3379, 2355, 3410, 2421), 3.0064, 25.31, (251, 239, 202), '4fcca2ab533326de569716eaa872498e5eabbb40e938a7a0f3a5feac8c06e8d8'),
    ('mainline.png', 'qz25t', (3653, 2355, 3684, 2421), 3.0064, 25.31, (251, 239, 202), '4fcca2ab533326de569716eaa872498e5eabbb40e938a7a0f3a5feac8c06e8d8'),
    ('speed1.png', 'cr400af', (2242, 3272, 2337, 3385), 3.8646, 89.9171, (36, 62, 88), '90c2c61a096920fc49563067717941a90ce687185516ae2a92217afc5e4f9b33'),
    ('speed1.png', 'cr400af', (2955, 3272, 3034, 3385), 3.0145, 73.0942, (36, 62, 88), 'deaa9b79e10916b2c6c5fc91eb3a0eb73ca18cd3c085c15668f92760bd83ed90'),
    ('speed1.png', 'cr400bf', (11, 3429, 85, 3542), 3.5765, 68.5302, (36, 62, 88), 'ee180dfad6d8eff49c594e1041ba4f87c19535b8d308bd34b9f4bc241322a2f7'),
    ('speed1.png', 'cr400afa', (951, 3429, 1025, 3542), 3.5765, 68.5302, (36, 62, 88), '4421b99c5fc2e23f3b4257e730c196e239787987c76670707b1ec6ff38b14faa'),
    ('speed2.png', 'cr300af', (2121, 2824, 2195, 2937), 3.5765, 68.5302, (36, 62, 88), 'd05b772cb5a6e19d64307641a3cbdec906a7653d05c923caf1cedf1304826fdb'),
    ('speed2.png', 'cr300bf', (3061, 2824, 3135, 2937), 3.5765, 68.5302, (36, 62, 88), '185442e0f0b15b33733b4ca6cc8a13e6084b0c81bf4d9b9289b3c2cc9e2face3'),
    ('speed3.png', 'cr200j', (2543, 3016, 2617, 3129), 3.5765, 68.5302, (36, 62, 88), '34a75b71ab17870ab1e483ae2eeecc48d0931ce6febc9996ce7b32a3dc31a20e'),
    ('speed3.png', 'crh1a', (11, 3173, 85, 3286), 3.5765, 68.5302, (36, 62, 88), '3c4fec8bcd09af15f6e22ebd4204de8d6a50d16efa3170386fb090716884331d'),
    ('speed3.png', 'crh2a', (951, 3173, 1025, 3286), 3.5765, 68.5302, (36, 62, 88), 'c84699b8366ad0c262042c144386117c25f32d0f04fa95aec59f68e79e6e41f9'),
    ('speed4.png', 'crh3c', (2121, 2888, 2195, 3001), 3.5765, 68.5302, (36, 62, 88), '2951428ee4ed218e43a05ba5835ba97cda0414a529f2bb20769648b059cd0433'),
    ('speed4.png', 'crh5a', (3061, 2888, 3135, 3001), 3.5765, 68.5302, (36, 62, 88), '0771a6edb9c02ca7094d29a7ef84b56252947a78c6af95412f8ab77a8ff7174a'),
    ('speed4.png', 'crh380a', (11, 3045, 85, 3158), 3.5765, 68.5302, (36, 62, 88), '3aa08fc5af02938d7ce1d9bfd80580de98b55378236fde0eed362f6e491e4579'),
    ('speed5.png', 'crh380b', (1277, 2376, 1351, 2489), 3.5765, 68.5302, (36, 62, 88), 'f24ddb2db4bd3cfdc27dcb9a9c2d9f28fbe5355a0f3eb7d4f4ae0489b6a6657d'),
    ('speed5.png', 'crh380cl', (2217, 2376, 2291, 2489), 3.5765, 68.5302, (36, 62, 88), '93056c37179e45f7b71cb59df0da13dc65c981a1cf357d797eee56b299f92f6b'),
    ('speed5.png', 'crh380d', (3157, 2376, 3231, 2489), 3.5765, 68.5302, (36, 62, 88), '98d583fac4b4606c79537f99129a2b96f78678f02f5016c10862b9839037914d'),
)

@lru_cache(None)
def _mask(w,h,left,mark_width):
    from PIL import ImageDraw
    # Original artwork used a 288-unit high panel with a 13-unit bleed.
    scale=12
    mask=Image.new('L',(w*scale,h*scale))
    pen=ImageDraw.Draw(mask)
    for part in contours():
        pen.polygon([(round((left+x*mark_width/84.)*scale),
                      round((13+(y-2)*262./96.)*h*scale/288.))
                     for x,y in part],fill=255)
    return np.asarray(mask.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float64)[:,:,None]/255

def retouch(im,row):
    name,key,box,left,mark_width,ink,sha=row
    area=im.crop(box)
    assert hashlib.sha256(area.tobytes()).hexdigest()==sha, (name,key,box)
    raw=np.array(area)
    height,width,_=raw.shape
    # Interpolate existing enamel by row. The two unprinted edges must match.
    a=raw[:,0:1,:3].astype('float64')
    b=raw[:,-1:,:3].astype('float64')
    assert np.max(abs(a-b))<=3, (name,key)
    u=np.linspace(0.,1.,width)[None,:,None]
    substrate=(1-u)*a+u*b
    mask=_mask(width,height,left,mark_width)
    art=mask*np.asarray(ink)+(1-mask)*substrate
    raw[:,:,0:3]=np.rint(art).clip(0,255).astype('uint8')
    im.paste(Image.fromarray(raw),box[:2])

def apply(vs,read,write):
    by=defaultdict(list)
    for row in _PATCH: by['assets/mtr/cnrail/'+row[0]].append(row)
    for name,rows in by.items():
        with Image.open(io.BytesIO(read(name))) as src:im=src.convert('RGBA')
        for row in rows:retouch(im,row)
        buf=io.BytesIO()
        im.save(buf,format='PNG',compress_level=3)
        write(name,buf.getvalue())
    return {'railway insignia':len(_PATCH),'atlases':len(by)}
