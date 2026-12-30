"""Optional offline retrace. Pass an input folder containing these originals:
smt.jpg    http://www.smtdc.com/cn/images/cf-s_01.jpg
wuhu.svg   https://www.wuhurailtransit.com/uploadfiles/images/image/logo_t1.svg?bG9nb190MS5zdmc=

Uses OpenCV, CairoSVG, Pillow, NumPy and mapbox-earcut only for tracing.
The pack build loads the resulting normalized triangles directly.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import sys

import cairosvg
import cv2
import mapbox_earcut
import numpy as np
from PIL import Image

def logo(name, digest):
    raw = (Path(sys.argv[1])/name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Please verify reference size and crop for '+name)
    return raw


def trace(a, eps):
    contours, h = cv2.findContours(a, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    shapes = []
    for i, item in enumerate(h[0]):
        if item[3] != -1 or cv2.contourArea(contours[i]) < 32:
            continue
        rings = [i]
        j = item[2]
        while j >= 0:
            rings.append(j)
            j = h[0,j,0]
        p = [cv2.approxPolyDP(contours[j], eps, True).reshape((-1,2)) for j in rings]
        p = [q for q in p if len(q)>2]
        points = np.vstack(p).astype(np.float64)
        ends = np.cumsum(list(map(len,p))).astype(np.uint32)
        ids = mapbox_earcut.triangulate_float64(points, ends)
        shapes.append(points[ids].reshape((-1,3,2)))
    q = np.vstack(shapes)
    q -= q.min((0,1))
    q /= q.max((0,1))
    print(len(shapes),len(q))
    return q.round(6).tolist()


if __name__ == '__main__':
    smt = logo('smt.jpg','080c5af5b45ccbd7b4a2daf3263988422bac22d52fa0609b072f6307ef8f4384')
    wu = logo('wuhu.svg','14cdf044307398624a5b10416cdd719469b21ebb6f3c522216771b6ad41a2883')
    smt = Image.open(BytesIO(smt)).crop((40,21,102,56)).resize((744,420),Image.Resampling.BICUBIC)
    wu = Image.open(BytesIO(cairosvg.svg2png(bytestring=wu,output_width=2700)))
    cv2.setNumThreads(1)
    atlas = {'smt':trace((136>np.asarray(smt)[:,:,0]).astype('uint8'),1.45),
             'wuhu':trace((127<np.asarray(wu)[:,:675,3]).astype('uint8'),1.2)}
    Path(__file__).with_name('contours.json').write_text(json.dumps(atlas,separators=(',',':'))+'\n')
