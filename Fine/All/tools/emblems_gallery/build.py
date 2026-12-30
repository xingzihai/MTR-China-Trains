# SPDX-License-Identifier: AGPL-3.0-only
"""Build an offline public gallery from rendered model data. No reference photos."""
import argparse
import base64
import csv
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
WEB=re.compile(r'https?://[^\s]+')
def rows(text):
    return list(csv.reader(text.lstrip('\ufeff').splitlines(),delimiter='\t'))[1:]
def read(path):
    return rows(path.read_text(encoding='utf8'))
def safe_json(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def pack(key, blob):
    return '<script type="application/octet-stream" id="bin-'+key+'">'+base64.b64encode(blob).decode()+'</script>\n'
def extract(html,dest):
    dest.mkdir(exist_ok=True,parents=True)
    n=0
    pat=re.compile(rb'<script type="application/octet-stream" id="bin-([a-z0-9_]+-(?:front|side)(?:-old|-new)?\.(?:webp|json))">([A-Za-z0-9+/=]+)</script>')
    for match in pat.finditer(html.read_bytes()):
        (dest/match[1].decode('ascii')).write_bytes(base64.b64decode(match[2],validate=True))
        n+=1
    if n<660:raise ValueError('Incomplete gallery')
    print(n,'model files extracted')
def thumbnail(path):
    with Image.open(path) as im:
        im.thumbnail((142,144),Image.Resampling.LANCZOS)
        f=BytesIO()
        im.save(f,'WEBP',quality=86)
        return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
def build(args):
    tools=ROOT/'Fine'
    data=read(args.fleet)
    if args.guide.suffix=='.zip':
        with ZipFile(args.guide) as z:guide=rows(z.read('FORMATIONS.tsv').decode('utf-8-sig'))
    else:guide=read(args.guide)
    forms={row[0]:row for row in guide}
    letters={k:(txt,diff) for k,txt,diff in read(tools/'detail/lettering.tsv')}
    sources={}
    for k,what,url,*_ in read(tools/'detail/mark_sources.tsv'):
        for link in WEB.findall(url):
            sources.setdefault(k,{}).setdefault(link,what)
    catalog={}
    for family in ('Rail','Metro','Urban'):
        cat=(tools/family/'gallery/catalog.js').read_text(encoding='utf8')
        catalog.update({c['key']:c for c in json.loads(cat.split('=',1)[1].strip().rstrip(';'))})
    assert len(data)==len(forms)==len(catalog)==len(letters)==170
    assert {row[1] for row in data}==set(forms)==set(catalog)==set(letters)
    cards=[]
    paths=[]
    for n,row in enumerate(data,1):
        name,k,series,count,length,parking,dev,joints,display,dial,door,s4,s3,_,maker,order=row
        assert re.fullmatch('[a-z0-9_]+',k) and forms[k][-1]==order and forms[k][2]==count
        sequence=forms[k][-2].split(' → ')
        assert len(order.split(','))==len(sequence)==int(count)
        note,diff=letters[k]
        refs=sources.get(k,{}).copy()
        for url in WEB.findall(note):refs.setdefault(url,'字形资料')
        note=' '.join(WEB.sub('',note).split())
        item=catalog[k]
        views={}
        for view in ('front','side'):
            stem=k+'-'+view
            path=args.media/(stem+'.json')
            if view=='front' and k in {'25g','25t','25b','25k','qz25t','p70','x70','c70','gq70','nx70'}:continue
            metadata=json.loads(path.read_text())
            paths.extend([path,args.media/(stem+'.webp')])
            if metadata.get('box'):paths.extend(args.media/(stem+'-'+s+'.webp') for s in ('old','new'))
            views[view]={i:v for i,v in metadata.items() if i!='hash'}
        changed=diff!='本次未变动'
        assert changed==any('box' in v for v in views.values()),k
        thumb=thumbnail(args.media/(k+'-'+next(iter(views))+'.webp'))
        cards.append(dict(k=k,n=n,name=name,series=series,model=item.get('model',''),maker=maker,thumb=thumb,
                          views=views,changed=changed,note=note,diff=diff,refs=list(refs.items()),
                          count=count,length=length,parking=parking,dev=dev,joints=joints,display=display,dial=dial,
                          s4=s4,s3=s3,cars=sequence,ids=order.split(',')))
    assert sum(len(c['views']) for c in cards)==330
    assert sum(c['changed'] for c in cards)==164
    html=(HERE/'template.html').read_text(encoding='utf8')
    html=html.replace('/*STYLE*/',(HERE/'gallery.css').read_text(encoding='utf8'))
    html=html.replace('/*CODE*/',(HERE/'gallery.js').read_text(encoding='utf8')).replace('/*DATA*/',safe_json(cards))
    head,tail=html.split('<!--MEDIA-->')
    with args.output.open('w',encoding='utf-8',newline='\n') as f:
        f.write(head)
        for path in paths:f.write(pack(path.name,path.read_bytes()))
        f.write(tail)
    print(len(cards),'formations, 330 matched views,',len(paths),'files,',args.output.stat().st_size,'bytes')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('media',type=Path)
    p.add_argument('guide',type=Path,help='MTR 4 Emblems resource pack or FORMATIONS.tsv')
    p.add_argument('output',type=Path)
    p.add_argument('--fleet',type=Path,default=ROOT/'docs/precision.tsv')
    p.add_argument('--extract',type=Path,help='Rebuild media files from a released gallery first')
    a=p.parse_args()
    if a.extract:extract(a.extract,a.media)
    build(a)
