"""Package the inspections and the 170 consist thumbnails as an offline sheet."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys, csv, json, base64, io
from precision_view import SHOTS

def embed(path):
    return 'data:image/jpeg;base64,'+base64.b64encode(path.read_bytes()).decode()

def run(old,new,report,guide,output):
    data=list(csv.reader(report.open(encoding='utf-8-sig'),delimiter='\t'))[1:]
    cars={r[0]:r[-2] for r in list(csv.reader(guide.open(encoding='utf-8-sig'),delimiter='\t'))[1:]}
    assert len(cars)==len(data)==170
    for r in data:
        r.extend((cars[r[1]],embed(new/('v-'+r[1]+'.jpg'))))
    shots={k:[t,embed(old/(k+'.jpg')),embed(new/(k+'.jpg'))] for k,t,*rest in SHOTS
           if (old/(k+'.jpg')).is_file() and (new/(k+'.jpg')).is_file()}
    first=['joint1','emu','hxd','gzRoof','side','gz','afSeats','business','shRoof','hk']
    displays=[shots[k] for k in first if k in shots]+[v for k,v in shots.items() if k not in first]
    template=Path(__file__).with_name('precision_report.html').read_text()
    js=lambda data: json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    output.write_text(template.replace('/*pairs*/',js(displays)).replace('/*fleet*/',js(data)),encoding='utf-8')
    print(len(displays),'comparisons,',len(data),'consists',output.stat().st_size)

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
