"""Export selected metro lines with all their vehicles and dependencies (Python 3.9+)."""
import argparse
import json
from pathlib import Path
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'ChinaMetro-Fine-MTR4-1.21.4.zip'
INDEX = 'assets/mtr/mtr_custom_resources.json'
CATALOG = ROOT / 'gallery' / 'catalog.js'


def catalog():
    data = CATALOG.read_text('utf8').split('=', 1)[1].strip().rstrip(';')
    return json.loads(data)


def normalize(text):
    text = unicodedata.normalize('NFKC', text).lower()
    return ''.join(text.split()).translate(str.maketrans('觀灣黃龍調嶺鐘環鐵號線臺園綠紅運義機場達車貿廈產業東總區醫長慶興烏岡橋門國際樂館體莊', '观湾黄龙调岭钟环铁号线台园绿红运义机场达车贸厦产业东总区医长庆兴乌冈桥门国际乐馆体庄', '-'))


def resolve(cards, terms):
    """Recognize regions, cities, line keys, or full line labels. Keep catalog order."""
    choices = {}
    for card in cards:
        for item in (card['region'], card['city'], card['key'], card['label']):
            choices.setdefault(normalize(item), set()).add(card['key'])
    keys = set()
    for term in terms:
        matching = choices.get(normalize(term))
        if not matching:
            raise ValueError(f'无法识别“{term}”。省略所有参数可列出地区、城市和线路代号。')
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
        meta = json.loads(source.read('pack.mcmeta'))
        meta['pack']['description'] = (
            f'中国地铁  ·  自选 {len(chosen)} 款编组 / {len(ids)} 个车辆条目\n'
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
            elif isinstance(node, str) and node.startswith('mtr:cnmetro/'):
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
    print(f'{len(chosen)} 款编组  ·  {len(ids)} 个车辆条目  ·  {output}')
    print('请在自选包与地铁完整版之间选择一个启用，避免重复条目。')


def main():
    parser = argparse.ArgumentParser(description='按地区、城市或线路生成独立地铁资源包，可混合选择。')
    parser.add_argument('items', nargs='*', help='例如 华北 深圳 cd3。留空列出全部选项。')
    parser.add_argument('--output', type=Path, default=ROOT / 'ChinaMetro-Fine-Selected.zip',
                        help='指定新 ZIP 的路径。默认保存到 Metro/ChinaMetro-Fine-Selected.zip。')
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
