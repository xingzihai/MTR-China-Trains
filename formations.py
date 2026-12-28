"""Export a browser-readable and printable sequence of cars for each MTR siding."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import json
from itertools import groupby
from math import ceil

ROOT = Path(__file__).resolve().parent
HEADER = """# 车厂编组清单

[返回首页](../README.md) · [国铁与高铁](#国铁与高铁) · [地铁](#地铁) · [有轨电车单轨与磁浮](#有轨电车单轨与磁浮)

使用 Ctrl + F 搜索城市、车型或车厢 ID。点开一款车型，按车位从前往后逐节添加。车位范围表示同一条目需要连续添加多次。停车轨建议值按全长加 3 格再向上取到 5 格的倍数估计，还需检查站台、弯道、受电弓和梁体净空。

"""

def write(base=ROOT):
    text = [HEADER]
    for project,name in [('Rail','国铁与高铁'),('Metro','地铁'),('Urban','有轨电车单轨与磁浮')]:
        data = (base/'Fine'/project/'gallery/catalog.js').read_text(encoding='utf-8')
        cards = json.loads(data.split('=',1)[1].strip().rstrip(';'))
        text.append(f'## {name}\n')
        for card in cards:
            cars = card['formation']
            length = round(sum(c['length'] for c in cars),3)
            reserve = 5*ceil((length+3)/5)
            label = card['label']
            title = f"{label} · {card['model']} · {len(cars)} 节 · 建议 {reserve} 格"
            text.append(f'<details>\n<summary>{title}</summary>\n\n{card["track"]}　·　全长 {length:g} 格\n\n{card["note"]}\n')
            text.append('| 车位 | 车辆名称 | 车辆 ID |\n| --- | --- | --- |')
            n=1
            for key,entries in groupby(cars,lambda c:c['id']):
                repeated=list(entries)
                end=n+len(repeated)-1
                numbers=f'{n:02}' if end==n else f'{n:02}–{end:02}（×{len(repeated)}）'
                text.append(f'| {numbers} | {repeated[0]["name"]} | `{key}` |')
                n=end+1
            text.append('\n</details>\n')
    out=ROOT/'docs/formations.md'
    out.parent.mkdir(exist_ok=True)
    out.write_text('\n'.join(text),encoding='utf-8')

if __name__=='__main__':
    write()
