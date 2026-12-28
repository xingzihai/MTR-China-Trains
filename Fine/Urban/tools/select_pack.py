"""Export selected urban rail vehicles with all their vehicles and dependencies (Python 3.9+)."""
import argparse
import json
from pathlib import Path
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'ChinaUrban-Fine-MTR4-1.21.4.zip'
INDEX = 'assets/mtr/mtr_custom_resources.json'
CATALOG = ROOT / 'gallery' / 'catalog.js'


def catalog():
    data = CATALOG.read_text('utf8').split('=', 1)[1].strip().rstrip(';')
    return json.loads(data)


def normalize(text):
    text = unicodedata.normalize('NFKC', text).lower()
    return ''.join(text.split()).replace("磁悬浮","磁浮").translate(str.maketrans('觀灣線號臺環軌輕運', '观湾线号台环轨轻运', '-'))


def resolve(cards, terms):
    """Recognize regions, cities, line keys, or full line labels. Keep catalog order."""
    choices = {}
    for card in cards:
        if card.get('area'):choices.setdefault(normalize(card['area']),set()).add(card['key'])
        family={'medium':'捷运','tram':'有轨电车','heritage':'有轨电车','sky':'单轨','saddle':'单轨','fast':'磁浮','maglev':'磁浮'}[card['kind']]
        for item in (family,card['kind'], card['region'], card['city'], card['key'], card['label']):
            choices.setdefault(normalize(item), set()).add(card['key'])
    keys = set()
    for term in terms:
        matching = choices.get(normalize(term))
        if not matching:
            raise ValueError(f'无法识别“{term}”。省略所有参数可列出类别、城市和线路代号。')
        keys.update(matching)
    return [c for c in cards if c['key'] in keys]


def select(chosen, output):
    ids = {v['id'] for c in chosen for v in c['formation'] + c['cars']}
    if not ids:
        raise ValueError('未选择任何车辆。')
    with zipfile.ZipFile(SOURCE) as source:
        config = json.loads(source.read(INDEX))
        config['vehicles'] = [v for v in config['vehicles'] if v['id'] in ids]
        if {v['id'] for v in config['vehicles']} != ids:
            raise ValueError('图鉴和资源包车辆不一致，请使用同一版本的两个文件。')
        tracks={'curban_'+c['trackKey'] for c in chosen}
        config['rails']=[t for t in config['rails'] if t['id'] in tracks]
        assert len(config['rails'])==len(tracks)
        meta = json.loads(source.read('pack.mcmeta'))
        meta['pack']['description'] = (
            f'中国城市轨道  ·  自选 {len(chosen)} 款列车 / {len(ids)} 个车辆条目\n'
            'Minecraft 1.21.4   |   MTR 4'
        )
        assets = {'pack.png'}

        def collect(node):
            # Gangway textures are linked from model properties, not directly by vehicles.
            if isinstance(node, dict):
                for child in node.values():
                    collect(child)
            elif isinstance(node, list):
                for child in node:
                    collect(child)
            elif isinstance(node, str) and node.startswith('mtr:cnurban/'):
                name = 'assets/' + node.replace(':', '/')
                if name in assets:
                    return
                source.getinfo(name)
                assets.add(name)
                if name.endswith(('.json', '.bbmodel')):
                    collect(json.loads(source.read(name)))

        collect(config)
        with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as out:
            for name, obj in [('pack.mcmeta', meta), (INDEX, config)]:
                out.writestr(name, json.dumps(obj, ensure_ascii=False, indent=2).encode('utf8'))
            for name in sorted(assets):
                out.writestr(name, source.read(name))
    print('、'.join(c['label'] for c in chosen))
    print(f'{len(chosen)} 款列车  ·  {len(ids)} 个车辆条目  ·  {output}')
    print('请在自选包与城轨完整版之间选择一个启用，避免重复条目。')


def main():
    parser = argparse.ArgumentParser(description='按类别、城市或线路生成独立城轨资源包，可混合选择。')
    parser.add_argument('items', nargs='*', help='例如 高速磁浮 重庆 gzh。留空列出全部选项。')
    parser.add_argument('--output', type=Path, default=ROOT / 'ChinaUrban-Selected.zip',
                        help='指定新 ZIP 的路径。默认保存到 Urban/ChinaUrban-Selected.zip。')
    args = parser.parse_args()
    cards = catalog()
    if not args.items:
        for card in cards:
            print(f"{card['region']}  {card['key']:7s} {card['label']}  ·  {card['model']}")
        return
    try:
        select(resolve(cards, args.items), args.output)
    except FileExistsError:
        parser.error('文件已存在，请用 --output 指定另一个文件名。')
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
