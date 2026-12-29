"""Collect the finished v1.2.0 offline viewer without build caches or game assets."""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
import ast
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parents[3]
PICKER = 'MTR-China-Trains-Select.html'
GUIDES = {'Rail': ('列车图鉴', 54), 'Metro': ('地铁图鉴', 66), 'Urban': ('城市轨道图鉴', 50)}
README = """# MTR China Trains · 离线图鉴与驾驶室 v1.2.0

完整解压后，用浏览器打开 [Fine/列车总览.html](Fine/列车总览.html)，保留各个子目录。三维看车和驾驶练习需要支持 WebGL 2 的浏览器及可用的图形加速。

- 搜索城市、车名或车辆 ID，点击「查看编组」核对车位和留长。也可以直接查阅 [170 款编组清单](docs/formations.md)。
- 点击「三维看车」切换视角，拖动旋转，滚轮缩放，按住 Shift 拖动平移。在有过道的车厢里，选「客室漫游」后可以用 W、S 键前后移动。各系列的「新旧对比」可拖动分界线，查看同一机位下两版模型的细节。
- 进入驾驶室练习在 420 米处停车。↑ 加档，↓ 减档，0 惰行，B 切换至 B5 制动，空格紧急制动，停车后按 ← 开关门。虚线显示施加 B5 后预计还会行驶的距离。网页中的光照、报站和驾驶练习为离线演示，游戏内操作以 MTR 为准。
- 在游戏中使用车辆，请另行下载 [v1.2.0 完整追加包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/ChinaTrains-All-MTR4-1.21.4.zip)。只需部分编组时，打开 [自选打包](MTR-China-Trains-Select.html)，选择本地完整 ZIP 和所需车型，点「保存自选包」。把完整包或自选包二选一放入 resourcepacks，停用包含同一车辆的其他包。
- 「看沿线镜头」会打开[放映室](film/Player.html)。如需播放，请将 [v1.1.1 完整宣传片](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4) 按原文件名 MTR-China-Trains-170-Music.mp4 放到 film 目录中。

powered by xingzihai · [项目与源码](https://github.com/xingzihai/MTR-China-Trains/tree/v1.2.0) · [许可](LICENSE) · [免费声明](Fine/All/NOTICE.txt) · [文件校验](SHA256SUMS.txt)
"""


def settings(script, name='VIEWS'):
    """Read the renderer's shot lists without importing its graphics libraries."""
    for node in ast.parse(script.read_bytes()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', None) == name:
            return ast.literal_eval(node.value)
    raise ValueError(f'Missing {name} in {script}')


def series_files(group, guide, expected, chosen):
    """Follow the actual catalogue and shot lists, never a glob of old renders."""
    base = ROOT / 'Fine' / group
    gallery = base / 'gallery'
    tools = base / 'tools'
    for name in (guide+'.html', '三维看车.html', '新旧对比.html', 'preview.png', 'cab.png', 'interior.png'):
        yield base / name
    if group == 'Urban':
        yield base / 'gear.png'
    for name in ('catalog', 'drive', 'env', 'light', 'route'):
        yield gallery / (name+'.js')

    raw = (gallery / 'catalog.js').read_text('utf8')
    cards = json.loads(raw.split('=', 1)[1].strip().rstrip(';'))
    if len(cards) != expected or len({c['key'] for c in cards}) != expected:
        raise ValueError(f'Expected {expected} formations for {group}')
    textures = set()
    for card in cards:
        key = card['key']
        ids = [c['id'] for c in card['formation']]
        if (not re.fullmatch(r'[a-z0-9_]+', key) or card['image'] != 'gallery/'+key+'.jpg' or
                (group, ids) != chosen.get(key)):
            raise ValueError(f'Selector and catalogue disagree on {group}/{key}')
        yield base / card['image']
        mesh = gallery / '3d' / (key+'.js')
        # Read just the header. The rest may contain many megabytes of base64.
        with mesh.open('rb') as f:
            header = f.read(256)
        match = re.match(rb'window\.showStock\(\{"key":"([a-z0-9_]+)","atlas":"([a-z0-9_]+)"', header)
        if not match or match[1].decode() != key:
            raise ValueError(f'Unexpected WebGL data in {mesh}')
        textures.add(match[2].decode())
        yield mesh
    for name in sorted(textures):
        yield gallery / '3d' / (name+'.js')

    for key, *_ in settings(tools / 'cabposter.py'):
        yield gallery / ('cab_'+key+'.jpg')
    for view in settings(tools / 'interiors.py'):
        key = view[0][view[1]] if group == 'Rail' else view[0]
        yield gallery / ('inside_'+key+'.jpg')
    if group != 'Rail':
        for key in settings(tools / 'demo.py', 'MODELS'):
            for frame in range(25):
                yield gallery / 'doors' / f'{key}_{frame:02d}.jpg'
    page = (base / '新旧对比.html').read_text('utf8')
    scenes = re.findall(r'data-scene="([a-z0-9_]+)"', page)
    if len(set(scenes)) != 12:
        raise ValueError(f'Incomplete comparison page for {group}')
    for scene in scenes:
        for version in ('old', 'new'):
            yield gallery / 'compare' / f'{scene}-{version}.jpg'


def contents(pack, selector):
    with pack.open('rb') as f:
        digest = file_digest(f, 'sha256').hexdigest()
    html = selector.read_bytes()
    data = json.loads(html.split(b'<script type="application/json" id="data">', 1)[1].split(b'</script>', 1)[0])
    chosen = {c['key']: (c['group'], c['ids']) for c in data['cards']}
    if data['sha'] != digest or len(chosen) != 170:
        raise ValueError('Rebuild the selector for this game ZIP before packaging')
    files = {'README.md': README.encode('utf8'), PICKER: html}
    for name in (
        'LICENSE', 'film/Player.html', 'film/cover.jpg', 'docs/formations.md',
        'docs/interior-bj1.jpg', 'docs/interior-cr400af.jpg', 'docs/plate-cr400af.jpg',
        'Fine/列车总览.html', 'Fine/tour.css', 'Fine/tour.js', 'Fine/drive.js',
        'Fine/compare.js', 'Fine/compare.css', 'Fine/All/pack.png', 'Fine/All/consist.js',
        'Fine/All/consist.css', 'Fine/All/NOTICE.txt', 'Fine/All/CREDITS.md',
        'Fine/assets/textures/env.jpg', 'Fine/assets/textures/ENV.md', 'Fine/assets/textures/SOURCES.md',
    ):
        files[name] = ROOT / name
    for name in ('preview', 'interior-tp381', 'interior-tpbr', 'plate-hkt', 'plate-tw700t'):
        key = f'docs/{name}.jpg'
        if (ROOT / key).is_file():
            files[key] = ROOT / key
    for licence in ('AGPL-3.0-only', 'CC-BY-NC-SA-4.0', 'CC0-1.0'):
        key = f'Fine/All/LICENSES/{licence}.txt'
        files[key] = ROOT / key
    for group, (guide, expected) in GUIDES.items():
        for path in series_files(group, guide, expected, chosen):
            name = path.relative_to(ROOT).as_posix()
            if name in files or '..' in path.parts:
                raise ValueError('Invalid or duplicate path '+name)
            files[name] = path
    return files


def write(z, name, data):
    entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    method = ZIP_STORED if name.endswith(('.jpg', '.png')) else ZIP_DEFLATED
    z.writestr(entry, data, compress_type=method, compresslevel=3)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--pack', type=Path, required=True)
    p.add_argument('--selector', type=Path, required=True)
    a = p.parse_args()
    if a.output.suffix.lower() != '.zip' or a.output.resolve() == a.pack.resolve():
        p.error('Choose a separate gallery ZIP')
    files = contents(a.pack, a.selector)
    checksums = []
    with NamedTemporaryFile(dir=a.output.parent, prefix='.gallery-', delete=False) as tmp:
        path = Path(tmp.name)
    try:
        with ZipFile(path, 'w') as archive:
            for name, src in sorted(files.items()):
                data = src if isinstance(src, bytes) else src.read_bytes()
                if (not data or (name.endswith('.jpg') and not data.endswith(b'\xff\xd9')) or
                        ('/gallery/3d/' in name and not data.rstrip().endswith(b');'))):
                    raise ValueError('Incomplete file '+name)
                write(archive, name, data)
                checksums.append(f'{sha256(data).hexdigest()}  {name}\n')
            write(archive, 'SHA256SUMS.txt', ''.join(checksums).encode('utf8'))
        path.chmod(0o644)
        path.replace(a.output)
    finally:
        path.unlink(missing_ok=True)
    print(f'{a.output.name}  {len(files)+1} files, {a.output.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
