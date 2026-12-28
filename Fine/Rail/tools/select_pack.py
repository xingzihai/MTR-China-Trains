"""Export a small stand-alone pack by model key (Python 3.9+, no dependencies)."""
from pathlib import Path
import argparse
import json
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'ChinaRail-Fine-MTR4-1.21.4.zip'
INDEX='assets/mtr/mtr_custom_resources.json'
CATALOG=ROOT/'gallery'/'catalog.js'

def catalog():
    return {c['key']:c for c in json.loads(CATALOG.read_text('utf8').split('=',1)[1].strip().rstrip(';'))}

def select(cards,keys,output):
    chosen=[cards[key] for key in dict.fromkeys(keys)]
    ids={v['id'] for c in chosen for v in c['formation']+c['cars']}
    assets={'pack.png'}
    with zipfile.ZipFile(SOURCE) as z:
        config=json.loads(z.read(INDEX))
        config['vehicles']=[v for v in config['vehicles'] if v['id'] in ids]
        assert {v['id'] for v in config['vehicles']}==ids
        meta=json.loads(z.read('pack.mcmeta'))
        meta['pack']['description']=f'中国铁路  ·  自选 {len(ids)} 个车辆条目\nMinecraft 1.21.4   |   MTR 4'
        def collect(node):
            if isinstance(node,dict):
                for item in node.values(): collect(item)
            elif isinstance(node,list):
                for item in node: collect(item)
            elif isinstance(node,str) and node.startswith('mtr:cnrail/'):
                name='assets/'+node.replace(':','/')
                if name in assets: return
                assets.add(name)
                if name.endswith('.json'): collect(json.loads(z.read(name)))
        collect(config)
        with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as out:
            for name,obj in [('pack.mcmeta',meta),(INDEX,config)]:
                out.writestr(name,json.dumps(obj,ensure_ascii=False,indent=2).encode('utf8'))
            for name in sorted(assets): out.writestr(name,z.read(name))
    print(f'{len(ids)} 个车辆条目  ·  {output}')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='自选车型，自动带上示例编组所需的机车和车厢。')
    parser.add_argument('keys',nargs='*',help='图鉴车型代号。留空可列出全部选项。')
    parser.add_argument('--output',type=Path,default=ROOT/'ChinaRail-Fine-Selected.zip')
    args=parser.parse_args()
    cards=catalog()
    if not args.keys:
        for k,c in cards.items(): print(f"{k:12s} {c['name']}")
    else:
        keys=[k.lower().replace('-','') for k in args.keys]
        aliases={'crh2e2121':'crh2e','crh2e2463':'crh2eng','crh2ez':'crh2eng'}
        keys=[aliases.get(k,k) for k in keys]
        bad=set(keys)-set(cards)
        if bad: parser.error('无法识别的车型 '+', '.join(sorted(bad)))
        if args.output.exists(): parser.error('文件已存在，请用 --output 指定另一个文件名。')
        select(cards,keys,args.output)
