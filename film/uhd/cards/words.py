#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Restore the original on-screen labels to the UHD cards.
Usage: python3 words.py /path/to/MTR-China-Trains
Keep next to cards.py. Output in ./words/. Pass selected beat numbers to redo,
e.g. python3 words.py /path/to/MTR-China-Trains 149 150.
"""
import csv,sys
from pathlib import Path
import cards as base
from PIL import Image
R=base.R
sys.path.insert(0,str(base.edit/'motion'))
from typography import db,wordmark,basis
sections={}
for f in (R/'Promo/Velocity/source/data').glob('*.tsv'):
    for r in csv.reader(f.open(encoding='utf-8-sig'),delimiter='\t'):
        if r:sections[r[0]]='Metro' if f.stem.startswith('metro') else 'Urban' if f.stem.startswith('urban') else 'Rail'
c=base.prepare()
station=c.station
def station_uhd(ver,key):
    if 50<=int(base.ledger[key][0])<=82:return Image.new('RGBA',(868,172))
    return station(ver,key)
c.station=station_uhd
dest=Path('words')
dest.mkdir(exist_ok=True)
requested=set(map(int,sys.argv[2:]))
def labels(row):
    k=row['key']
    label=row['label']
    if k in db:return wordmark(k,label)
    if k=='tw700t':return label.replace(' ','  ')
    if row['plate']=='race170':return label
    if sections[k]=='Rail':return label.replace(' ','  ')
    if k=='hkq':return '香港 觀塘線'
    if sections[k]=='Metro' and not label.startswith('香港'):return label.replace(' ','地铁  ')
    return label
def save_badges(row,img,prefix='full'):
    for x,y,layer in base.badges.layers(row,170):
        img.alpha_composite(layer,(x,y))
    base.save(img,str(dest/f'{prefix}{int(row["beat"]):03d}.png'))
with (dest/'labels.tsv').open('w',encoding='utf-8') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['beat','key','label','model','speed_kmh','speed_type','stop','physical_sign'])
    for i,row in enumerate(base.rows['all'][:-1]):
        n=i+1;k=row['key']
        label=labels(row)
        c.names[k]=(label,row['model'])
        c.ledger[k][6]=basis(row['speed_type'])
        assert row['stop']==c.travel[k][4]
        w.writerow([n,k,label,row['model'],row['speed_kmh'],c.ledger[k][6],row['stop'] if not 50<=n<=82 else '',row['stop'] if 50<=n<=82 else ''])
        if requested and n not in requested:continue
        save_badges(row,c.namecard('all',i))
        if n%10==0:print(n,flush=True)
