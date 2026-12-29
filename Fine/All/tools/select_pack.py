"""Select complete formations from a built 1.2.0 archive, or export a matching
self-contained HTML picker. No raw mesh is decoded, edited or rebuilt.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

HERE=Path(__file__).resolve().parent
FINE=HERE.parents[1]
SOURCE=FINE.parent/'ChinaTrains-All-MTR4-1.21.4.zip'
INDEX='assets/mtr/mtr_custom_resources.json'
SERIES={'Rail':'国铁与高铁','Metro':'地铁','Urban':'有轨电车、单轨与磁浮'}
SHARED=('NOTICE.txt','CREDITS.md','LICENSES/CC-BY-NC-SA-4.0.txt','LICENSES/CC0-1.0.txt','pack.png')
BLOCK=4*1024*1024
META='pack.mcmeta'
CREDIT='powered by xingzihai'


def require(test,message):
    if not test:raise ValueError(message)


def encode(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


def catalogue():
    """Keep the full formation including reused cars and the corresponding guideway."""
    cards={}
    for name,category in SERIES.items():
        raw=(FINE/name/'gallery/catalog.js').read_text('utf8')
        for c in json.loads(raw.split('=',1)[1].strip().rstrip(';')):
            key=c['key']
            require(key not in cards,'重复车型 '+key)
            order=[v['id'] for v in c['formation']]
            require(order,'空编组 '+key)
            rail='curban_'+c['trackKey'] if 'trackKey' in c else None
            cards[key]=dict(key=key,label=c['label'],model=c['model'],series=category,
                            group=name,ids=order,track=rail,color=c['color'].lstrip('#'),
                            city=c.get('city',''),meters=round(sum(v['length'] for v in c['formation']),2))
    require(len(cards)==170,'请先生成全部三个系列的图鉴数据')
    return cards


def references(node):
    if isinstance(node,str):
        if node.startswith('mtr:'):yield 'assets/'+node.replace(':','/',1)
    elif isinstance(node,list):
        for obj in node:yield from references(obj)
    elif isinstance(node,dict):
        for obj in node.values():yield from references(obj)


class Fleet:
    def __init__(self,z,cards):
        self.z=z
        names=z.namelist()
        self.cfg=json.loads(z.read(INDEX))
        self.meta=json.loads(z.read(META))
        require(len(names)==len(set(names)) and all(n in names for n in SHARED),'缺少声明或包内路径重复')
        require(self.meta['pack']['pack_format']==46 and '1.2.0' in self.meta['pack']['description'],'需要 1.2.0 完整追加包')
        vehicles=self.cfg['vehicles']; rails=self.cfg['rails']
        expected={v for c in cards.values() for v in c['ids']}
        tracks={c['track'] for c in cards.values() if c['track']}
        require({v['id'] for v in vehicles}==expected and len(vehicles)==626,'车辆目录与追加包不匹配')
        require({v['id'] for v in rails}==tracks and len(rails)==5,'轨道目录与追加包不匹配')
        require(all(CREDIT in v['description'] for v in vehicles),'缺少车辆署名')
        self.files=[n for n in names if n.startswith('assets/mtr/') and n!=INDEX]
        ids={n:i for i,n in enumerate(self.files)}
        extras={}
        for n in self.files:
            require(n.startswith(('assets/mtr/cnrail/','assets/mtr/cnmetro/','assets/mtr/cnurban/'))
                    and '..' not in n and n.isascii() and '\\' not in n,'异常资源路径 '+n)
            if n.endswith('.json'):
                extras[n]=list(references(json.loads(z.read(n))))
            elif n.endswith('.obj') and not n.startswith('assets/mtr/cnurban/rail_'):
                # check_fleet verifies the material directive of every vehicle.
                extras[n]=[n.rsplit('/',1)[0]+'/coats.mtl']
        self.deps={}
        used=set()
        for item in vehicles+rails:
            pending=list(references(item))
            seen=set()
            while pending:
                n=pending.pop()
                if n in seen:continue
                require(n in ids,'依赖缺失 '+n)
                seen.add(n)
                pending.extend(extras.get(n,()))
            used.update(seen)
            self.deps[item['id']]=sorted(ids[n] for n in seen)
        require(used==set(ids),'发现无法归入编组的资源')
        require(set(names)==set(SHARED)|{INDEX,META}|used,'发现未识别的包内容')

    def subset(self,chosen):
        selection={i for c in chosen for i in c['ids']}|{c['track'] for c in chosen if c['track']}
        cfg={k:[v for v in entries if v['id'] in selection] for k,entries in self.cfg.items()}
        files=[self.files[i] for i in sorted({i for key in selection for i in self.deps[key]})]
        meta={'pack':dict(self.meta['pack'],description=f'中国列车 · 自选 {len(chosen)} 款 · 1.2.0\n{CREDIT}')}
        return meta,cfg,files

    def write(self,chosen,output):
        meta,cfg,files=self.subset(chosen)
        with ZipFile(output,'x') as dest:
            for n in (META,INDEX,*SHARED,*files):
                info=ZipInfo(n,(2026,1,1,0,0,0))
                info.external_attr=0o100644<<16
                data=encode(meta) if n==META else encode(cfg) if n==INDEX else self.z.read(n)
                dest.writestr(info,data,compress_type=ZIP_DEFLATED)
        print(f"{len(chosen)} 款编组，{len(cfg['vehicles'])} 个车辆条目，{len(cfg['rails'])} 种轨道，{output}")

    def page(self,source,cards,target):
        """Index only the compressed file ranges and a plain text manifest. The
        browser uses File.slice on the original ZIP, so even a large selection
        never needs to be unpacked or recompressed in full in the browser.
        """
        def record(name):
            info=self.z.getinfo(name)
            require(info.flag_bits==0 and not info.extra and name.isascii()
                    and info.compress_type in (ZIP_STORED,ZIP_DEFLATED),'不支持的 ZIP 成员格式 '+name)
            offset=info.header_offset+30+len(name)
            return [name,offset,info.compress_size,info.file_size,info.CRC,info.compress_type]
        digest=sha256();blocks=[]
        with source.open('rb') as f:
            for chunk in iter(lambda:f.read(BLOCK),b''):
                digest.update(chunk)
                blocks.append(sha256(chunk).hexdigest())
        data=dict(cards=list(cards.values()),total=source.stat().st_size,sha=digest.hexdigest(),
                  step=BLOCK,blocks=blocks,cfg=self.cfg,deps=self.deps,index=INDEX,
                  files=[record(n) for n in self.files],shared=[record(n) for n in SHARED])
        text=(HERE/'selector.html').read_text('utf8')
        text=text.replace('/* SELECTOR */',(HERE/'selector.js').read_text('utf8'))
        text=text.replace('<!-- MANIFEST -->',encode(data).decode().replace('<',r'\u003c'))
        target.write_text(text,'utf8')
        print('已写出离线选车工具',target)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys',nargs='*',help='编组代号，例如 cr400af hxd3d bj1 cq3。不选时打印目录。')
    p.add_argument('--source',type=Path,default=SOURCE)
    p.add_argument('--output',type=Path,default=Path('MTR-China-Trains-Selected.zip'))
    p.add_argument('--page',type=Path,help='生成与当前完整包一致的离线 HTML 工具')
    a=p.parse_args()
    cards=catalogue()
    if not (a.keys or a.page):
        for k,c in cards.items():print(f"{k:13s} {c['label']} · {c['model']}")
        return
    keys=list(dict.fromkeys(k.lower() for k in a.keys))
    if set(keys)-cards.keys():p.error('车型未知 '+', '.join(sorted(set(keys)-cards.keys())))
    if a.page and (a.page.suffix.lower()!='.html' or a.page.resolve()==a.source.resolve()):
        p.error('选车工具应写到单独的 .html 文件')
    with ZipFile(a.source) as z:
        fleet=Fleet(z,cards)
        if a.page:fleet.page(a.source,cards,a.page)
        if keys:fleet.write([cards[k] for k in keys],a.output)


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as e:sys.exit(str(e))
