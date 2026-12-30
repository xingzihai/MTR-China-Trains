#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Assemble a standalone file://-safe, local visual inspection book.

This script never fetches a photograph. The review sheets are for local use.
Copy the HTML together with its assets folder. See README.md for the schema.
"""
import argparse
from collections import Counter
from html import unescape
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).absolute().parent
GROUPS = ("Rail", "Metro", "Urban")
EVIDENCE = ("rail", "urban", "bjwh", "sh", "east", "tw", "west", "gz", "north")
# For trailer coaches and wagons, the primary model image is the side view.
SIDE_MAIN = frozenset("25g 25k 25t 25b qz25t c70 p70 nx70 x70 gq70".split())
TITLES = dict(Rail="铁路", Metro="地铁", Urban="其他城轨")
SAFE = re.compile(r'^[a-zA-Z0-9_-]+$')
# Prefer the exact URI. URLs for Wikimedia and mainland railway sites can
# legitimately contain Chinese file names, ampersands, parentheses or commas.
RAW_URL = re.compile(r"""https?://[^\s\u3000<>"\x00-\x1f，。；、【】《》|]+""", re.I)
PRIV = re.compile(r'(?:/tmp/|/home/|[A-Z]:[\\/])[^\s。；，、]+')
MISSING = {'-', '—', '/', '无', 'N/A', '暂缺', 'null', 'None'}
MEDIA = ('.png', '.jpg', '.jpeg', '.webp', '.avif')

def lines(path):
    if path.is_file():
        for n, raw in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
            if not raw.strip() or raw.lstrip().startswith('#'):
                continue
            parts = [part.strip() for part in raw.split('\t')]
            if parts[0].lower() not in {'key','id','车型','代号','编号','车型代号','车辆代号'}:
                yield n, parts

def urls(text):
    for match in RAW_URL.finditer(text):
        candidate = unescape(match.group()).rstrip(',.、;。）')
        # If an author put multiple URLs together with ASCII punctuation,
        # handle them without confusing commas inside photo filenames.
        for piece in re.split(r'[,;](?=https?://)',candidate):
            while piece.endswith(')') and piece.count('(') < piece.count(')'):
                piece = piece[:-1]
            piece = piece.rstrip("]'")
            try:
                u = urlsplit(piece)
                if u.scheme in ('http','https') and u.hostname and not u.username:
                    yield piece
            except ValueError:
                continue

def clean(s):
    res = PRIV.sub('',RAW_URL.sub('',s)).strip(' 　；｜|、')
    res=re.sub(r'(?:^|(?<=[。！？]))(?:\s*(?:实车|实拍|交付图|设计图|说明|图片|原图|另见|参考|资料|图源|链接|照片|来源)\s*[：:]?\s*)+[。.]?$','',res)
    res=re.sub(r'\s+[、。]','。',res).replace('。。','。')
    return '' if res in MISSING else ' '.join(res.split())

def combine(items):
    return ' · '.join(dict.fromkeys(clean(s) for s in items if clean(s)))

def parse_evidence(parts):
    """Map 5-column records and variations with presence, photo or notes fields."""
    fields=parts[1:]
    hits=[i for i,x in enumerate(fields) if RAW_URL.search(x)]
    links=list(dict.fromkeys(urls(' '.join(fields))))
    if len(fields) < 4:
        # Without evidence of column roles, do not manufacture a confidence.
        return {'detail':combine(fields), 'ref':links, 'confidence':'', 'advice':''}
    # Common files either add a column before the URL or several URLs in
    # sequence. Detect a confidence column independently if available.
    confs=[i for i,x in enumerate(fields[1:],1) if re.match(
        r'^(?:[高低中]|[ABC](?:$|[ +（(，：、-])|待核|待查|部分确认|仅同[线型]|不确定|未核|同车号|同批次|同型|未确认|待补|无图|缺图)',x)]
    first=hits[0] if hits else -1
    ci=next((i for i in confs if i>first and i<len(fields)-1),None)
    if ci is None:
        ci = first+1 if 0<first<len(fields)-1 else len(fields)-2
        while ci<len(fields)-1 and ci in hits:
            ci+=1
    detail=combine(fields[:ci])
    confidence=clean(fields[ci]) if ci<len(fields) else ''
    advice=combine(fields[ci+1:])
    # Some rows put a resource label in the URL column. Keep explanatory
    # text in the audit detail, but do not display stray separators.
    return {'detail':detail, 'ref':links, 'confidence':confidence, 'advice':advice}

def read_catalog(repo):
    cards = {}
    for group in GROUPS:
        p = repo/'Fine'/group/'gallery'/'catalog.js'
        data = json.loads(p.read_text(encoding='utf-8-sig').split('=',1)[1].rstrip().rstrip(';'))
        for row in data:
            k=row['key']
            if not SAFE.match(k) or k in cards:
                raise ValueError(f'Invalid vehicle identifier in {p.name}: {k!r}')
            hue = str(row.get('color','')).strip('#')
            cards[k]=dict(
                key=k, idx=len(cards)+1, label=row.get('label') or row['name'],
                group=group, type=TITLES[group], model=row.get('model',''), sideMain=k in SIDE_MAIN,
                series=row.get('category',''), city=row.get('city',''),
                line=row.get('line',''), number=str(row.get('number','')),
                hue=hue if re.fullmatch('[0-9a-fA-F]{6}',hue) else 'fa7859',
                evidence=[], fixes=[], typeNotes=[], art=[], images=[], files={})
    if len(cards)!=170: raise ValueError(f'Expected 170 published formations, found {len(cards)}')
    return cards

# Some reference tables use a common graphic name rather than a vehicle key.
# They document the reference material only. Never derive a fix from this list.
RAIL_TR={
 'rail-tra-classic.png': ('emu3000','台铁传统轮轨徽'),
 'rail-taroko-side.png': ('temu1000','太鲁阁号侧标'),
 'rail-taroko-nose.png': ('temu1000','太鲁阁号车头 TRA'),
 'rail-puyuma-tra.png': ('temu2000','普悠玛号侧标'),
 'rail-tr-initials.png': ('emu3000 emu900','台铁 TR 字标'),
 'rail-tr-full.png': ('emu3000','台铁组合标识'),
 'rail-tr-mono.png': ('emu3000','台铁单色轮轨徽'),
}
SIDE_REFS={
 'caf-official':('khlrt','CAF 原标'),
 'newtaipei-official':('dhlrt tpyel','新北捷运原标'),
 'tpdorts-official':('tpbr tp381','台北市捷运工程局局徽'),
 'taipei-official':('tpbr tp301 tp381','台北捷运企业标识，供区分运营方与工程局图形'),
 'wuhu.svg':('wu1 wu2','芜湖轨道交通原标'),
 'bjyu':('bjy','北京公交原标'),
}
def extra_sources(cards,base):
    logos=base/'logos'
    def add(keys,title,refs,mark=''):
        refs=list(dict.fromkeys(refs))
        if not refs: return
        for key in keys.split():
            if key not in cards: continue
            c=cards[key]
            if not mark and any(set(refs).issubset(e['ref']) for e in c['art']):continue
            src={'text':title,'ref':refs}
            if mark: src['graphic']=mark
            if src not in c['art']: c['art'].append(src)
    def read(p):
        return p.read_text(encoding='utf-8-sig') if p.is_file() else ''
    for _,row in lines(logos/'rail-tr.tsv'):
        if row[0] in RAIL_TR:
            keys,title=RAIL_TR[row[0]]
            add(keys,title,urls(' '.join(row)),row[0][:-4])
    for row in read(logos/'rail7-source.txt').splitlines():
        if row.startswith('THSRC.svg '):
            add('tw700t','高铁公司组合标识',urls(row))
        if row.startswith('TRC_logo_1.png '):
            add('emu3000 emu900','台铁公司网站组合标识',urls(row),'TRC_logo_1')
        if row.startswith('rail-emu800.png '):
            add('emu800','台铁手册中的 800 图文',urls(row),'rail-emu800')
    for _,row in lines(logos/'rail-12306.tsv'):
        if row[0]!='中国铁路12306': continue
        # Use only when a railway insignia is explicitly mentioned.
        for k,c in cards.items():
            if c['group']!='Rail':continue
            detail=' '.join(c['fixes']+[e['detail']+' '+e['advice'] for e in c['evidence']])
            if re.search('路徽|铁路12306|铁徽|铁路 12306|车徽',detail):
                add(k,'中国铁路 12306 路徽轮廓',urls(' '.join(row)),'rail-12306-mark')
    add('x70','中欧班列标识与集装箱涂装参考',urls(read(logos/'CR-Express.source.txt')),'CR-Express-container')
    add('lr1 lr5','港铁标志及轻铁图文资料',urls(read(logos/'mtr-light-rail.source.txt')))
    for file in sorted(logos.glob('*.url')):
        name=file.stem
        key=re.sub(r'[-.].*','',name)
        keys,title=SIDE_REFS.get(name,(key,'标识及位置参考'))
        add(keys,title,urls(read(file)))
    # Additional annotated asset credit lines for the six tram sets.
    tram={'嘉兴 T1':'jx','大连 202':'dl202','天水 1 号线':'ts','天津泰达':'teda','广州黄埔 THP1':'gzhp','文山普者黑 4 号线':'ws'}
    for line in read(logos/'u4-SOURCES.md').splitlines():
        match=re.match(r'^- \*\*(.*?)\*\*',line)
        if match and match[1] in tram:
            source=re.sub(r'\[([^\]]+)\]\((https?://[^\s]+?)\)(?=[^\x00-\x7f]|$)','<'+r'\2'+'> ',line)
            k=tram[match[1]]
            notes={'ts':'伯约号题字图片署名为 Takatsuki225，CC BY 4.0，提取文字轮廓后缩放并重新着色。',
                   'teda':'天津滨海快速 BMT 原标的 SVG 描本由 Jon C 和 Jkwchui 矢量化。'}
            add(k,notes.get(k,'局部实拍及图形参考'),urls(source))


def load_tables(cards, base):
    notices=[]
    sets=[base/(name+'.tsv') for name in EVIDENCE]
    for path in sets:
        if not path.is_file(): notices.append(f'未找到 {path.name}')
    complete=set()
    for path in sets + sorted(base.glob('rail[0-9]*.tsv')) + sorted(base.glob('urban[0-9]*.tsv')):
        if path not in sets and not re.fullmatch(r'(rail|urban)[0-9]+',path.stem): continue
        for n,row in lines(path):
            k=row[0].lower()
            if k not in cards:
                notices.append(f'{path.name} 第 {n} 行未知车型 {k}');continue
            if path not in sets and k in complete: continue
            record=parse_evidence(row)
            if not any(record.values()): continue
            if record not in cards[k]['evidence']:
                cards[k]['evidence'].append(record)
            if path in sets: complete.add(k)
    for n,row in lines(base/'fixes.tsv'):
        k=row[0].lower()
        if k not in cards: notices.append(f'fixes.tsv 第 {n} 行未知车型 {k}');continue
        fix=combine(row[1:])
        if fix and fix not in cards[k]['fixes']:
            cards[k]['fixes'].append(fix)
    # These are artwork references, not promises of an installed decal.
    for folder in (base, base/'logos'):
        for path in sorted(folder.glob('*-sources.tsv')):
            for _,row in lines(path):
                k=row[0].lower()
                src=dict(ref=list(dict.fromkeys(urls(' '.join(row[1:])))), text=combine(row[1:]))
                if k=='tytop':src['graphic']='tytop'
                for target in (('tyexp','tyloc') if k=='tytop' else (k,)):
                    if target in cards and src['ref'] and src not in cards[target]['art']:
                        cards[target]['art'].append(src)
        for path in sorted([*folder.glob('*-images.tsv'),*folder.glob('*-sides.tsv')]):
            for _,row in lines(path):
                k=row[0].lower()
                if k not in cards: continue
                c=cards[k]
                known={i for e in c['evidence']+c['art'] for i in e['ref']}
                for u in urls(' '.join(row[1:])):
                    if u not in known and u not in c['images']: c['images'].append(u)
    for _,row in lines(base/'type-notes.tsv'):
        k=row[0]
        if k not in cards:continue
        t=dict(text=combine(row[1:]),ref=list(dict.fromkeys(urls(' '.join(row[1:])))))
        if t not in cards[k]['typeNotes']:cards[k]['typeNotes'].append(t)
    extra_sources(cards,base)
    return notices

def copy_media(base, folder, cards):
    for k, card in cards.items():
        metro=card['group']=='Metro'
        candidates={'review': [('review',k)],
                    'orig': [('before' if metro else 'units',k)],
                    'new': [('after' if metro else 'units-new',k)],
                    'logo':[('logos',k)] if card['art'] else [],
                    'side':[('units',k+'-side')],
                    'sideNew':[('units-new',k+'-side')]}
        # Do not use a reference figure as a substitute for a model preview.
        for i,src in enumerate(card['art']):
            if src.get('graphic'):
                channel='ref'+str(i)
                candidates[channel]=[('logos',src['graphic'])]
                src['imageKey']=channel
        for channel,cases in candidates.items():
            src=next((p for sub,key in cases for ext in MEDIA if (p:=base/sub/(key+ext)).is_file() and p.stat().st_size>0),None)
            if src is None: continue
            target=folder/(k+'-'+channel+src.suffix)
            if not target.is_file() or (src.stat().st_size,src.stat().st_mtime_ns)!=(target.stat().st_size,target.stat().st_mtime_ns):
                shutil.copy2(src,target)
            card['files'][channel]='assets/'+target.name

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path,help='New folder for index.html and assets/')
    ap.add_argument('--repo',type=Path,default=Path.cwd(),help='MTR-China-Trains checkout')
    ap.add_argument('--base',type=Path,default=HERE.parent,help='Folder containing review/, before/, after/ and TSVs')
    ap.add_argument('--start',help='Preferred first vehicle, e.g. sh11')
    args=ap.parse_args()
    out=args.out.resolve();base=args.base.resolve();repo=args.repo.resolve()
    if not (repo/'Fine/Rail/gallery/catalog.js').exists() and (repo/'MTR-China-Trains').is_dir():
        repo=repo/'MTR-China-Trains'
    if out in {base,repo,HERE} or out in base.parents:
        ap.error('Use a dedicated output directory.')
    cards=read_catalog(repo)
    notes=load_tables(cards,base)
    assets=out/'assets';assets.mkdir(parents=True,exist_ok=True)
    copy_media(base,assets,cards)
    if args.start and args.start not in cards:
        ap.error('Unknown preferred vehicle')
    # Pick a representative with photos and current model if available.
    preferred=[cards[k] for k in ['sh11','sz11','sh1','bj14','cq1','hkm','cr400af'] if k in cards]+list(cards.values())
    best=max(preferred,key=lambda c: 8*('review' in c['files'])+4*bool(c['fixes'])+2*('new' in c['files'])+bool(c['evidence']))
    payload={'start':args.start or best['key'], 'cards':list(cards.values())}
    blob=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e')
    page=(HERE/'template.html').read_text(encoding='utf-8')
    page=page.replace('/*__CSS__*/',(HERE/'style.css').read_text(encoding='utf-8'))
    page=page.replace('/*__JS__*/',(HERE/'viewer.js').read_text(encoding='utf-8'))
    page=page.replace('__CATALOG_JSON__',blob)
    (out/'index.html').write_text(page,encoding='utf-8')
    coverage=['车型代号\t系列\t车型\t资料行\t参考链接\t对照图\t原包图\t本轮模型图\t有修改记录\t原包侧面\t本轮模型侧面']
    for k,c in cards.items():
        row=[k,c['type'],c['label'],len(c['evidence']),sum(len(e['ref']) for e in c['evidence']),
             *(int(key in c['files']) for key in ['review','orig','new']),int(bool(c['fixes'])),
             *(int(key in c['files']) for key in ['side','sideNew'])]
        coverage.append('\t'.join(str(i) for i in row))
    (out/'coverage.tsv').write_text('\n'.join(coverage)+'\n',encoding='utf-8-sig')
    ledger=['车型代号\t车型\t资料类型\t来源链接\t记录']
    for k,c in cards.items():
        for category,entries in [('实车核查',c['evidence']),('补充图片',[dict(ref=c['images'])]),('标识参考',c['art']),('字形核查',c['typeNotes'])]:
            for e in entries:
                for link in e['ref']:
                    ledger.append('\t'.join([k,c['label'],category,link,e.get('text',e.get('confidence',''))]))
    (out/'references.tsv').write_text('\n'.join(ledger)+'\n',encoding='utf-8-sig')
    for n in notes: print(n,file=sys.stderr)
    print('生成',out/'index.html')
    print('车型',len(cards),'有资料',sum(bool(c['evidence']) for c in cards.values()),
          '有修改记录',sum(bool(c['fixes']) for c in cards.values()))
    print('图像数量',dict(Counter(f for c in cards.values() for f in c['files'])))
    for name,missing in [('缺少资料',[k for k,c in cards.items() if not c['evidence']]),
                         ('缺少对照',[k for k,c in cards.items() if 'review' not in c['files']])]:
        if missing: print(name,' '.join(missing))
if __name__=='__main__': main()
