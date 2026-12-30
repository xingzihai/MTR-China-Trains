"""Compare actual MTR 4 and MTR 3 cab renders and the packed type transfers.

Provide both ZIPs, output directories from inspect_noses.py and a CSV path.
The dynamic destination panels in the upper windscreen are evaluated apart
from the static body, where the two renderers should produce the same paint.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
import sys, csv, json
from collections import defaultdict
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent
def compare(p4,p3,i4,i3,report):
    cab4,cab3=[json.loads((dir/'heads.json').read_text()) for dir in (i4,i3)]
    assert cab4==cab3 and len(cab4)==66
    verified=defaultdict(int)
    with ZipFile(p4) as z4,ZipFile(p3) as z3:
        for member in ('LETTERING.tsv','LETTERING.md','MARK_SOURCES.tsv','OPERATOR_MARKS.md'):
            assert z4.read(member)==z3.read(member)
        for name in ('LETTERING.tsv','MARK_SOURCES.tsv'):
            assert len(z4.read(name))>10000
        records=json.loads((root/'metro_digits/numbers.json').read_text())
        for page in sorted({r['atlas'] for r in records}):
            src=z4.read(page)
            assert src==z3.read(page.replace('assets/mtr/','assets/mtr/ct3/'))
            with Image.open(BytesIO(src)) as atlas:
                for r in records:
                    if r['atlas']!=page:continue
                    pixels=atlas.crop(tuple(r['box'])).convert('RGBA').tobytes()
                    assert sha256(pixels).hexdigest()==r['dst'],r['key']
                    verified[r['key']]+=1
        assert len(verified)==42 and sum(verified.values())==43
    total=0
    with report.open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['代号','静态号码区块校验数','车头主体像素数','主体最大通道差','主体通道差超12的像素数','主体外通道差超12的像素数'])
        for key in sorted(cab4):
            a,b=[np.asarray(Image.open(d/(key+'.png')).convert('RGB'),dtype='i2') for d in (i4,i3)]
            assert a.shape==b.shape==(1152,1024,3)
            diff=np.abs(a-b).max(axis=2)
            # Optical centre y=1.95 m, 320 pixels/metre, include both edges.
            area=diff[336:960]  # 0.75 to 2.70 metres
            marked=int(np.count_nonzero(area>12))
            rest=int(np.count_nonzero(diff>12))-marked
            w.writerow([key,verified.get(key,0),area.size,int(area.max()),marked,rest])
            total+=marked
    print('66 metro cab pairs, 43 exact patches across 42 fleets, static pixels over 12:',total)
    assert total==0,'Examine the differing lower-cab pixels in '+str(report)
if __name__=='__main__':compare(*(Path(p) for p in sys.argv[1:]))
