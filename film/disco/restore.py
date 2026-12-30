#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Prepare the P2 4K project from the published source, Emblems and a local final mix."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import wave

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'source'
UHD = SOURCE / 'work/render/uhd-work'
INPUTS = {
    'restore.py': '3ce227021a3d74ea44f2e0710987b182ac66135776ac0a97004bfd6740227370',
    'VERSION.json': 'f804831604a0f1e461454c3421dd20a3759569418342a2d731fbd21d8e786901',
    'manifests/project.tsv': 'b13c3e294bd68624726e98449aa0d6142b50ec2041a203ef822200ea6afc305f',
}


def require(ok, msg):
    if not ok:
        sys.exit(msg)


def common_inputs(repo):
    """Use the verified shared scene and model assets, independently of the P1 film."""
    shared = repo / 'film/emblems'
    for name, digest in INPUTS.items():
        path = shared / name
        require(path.is_file(), f'Missing {path}. Point --repo at the complete project checkout.')
        raw = path.read_bytes().replace(b'\r\n', b'\n')
        require(hashlib.sha256(raw).hexdigest() == digest, f'Wrong base file: {path}')
    spec = importlib.util.spec_from_file_location('emblems_restore', shared / 'restore.py')
    common = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    info = json.loads((shared / 'VERSION.json').read_text())
    return common, info


def check_clock(repo):
    def table(path):
        with path.open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(f, delimiter='\t'))
    anchors = json.loads((UHD/'变速锚点.json').read_text())
    bounds = json.loads((UHD/'节拍帧.json').read_text())
    require(len(bounds)==195 and bounds[0]==0 and bounds[-1]==7004, 'Wrong frame grid')
    require(len(anchors)==198 and all(a<c and b<d for (a,b),(c,d) in zip(anchors,anchors[1:])), 'Invalid clock')
    require([p for p in anchors if p[0]%24==0]==[[24*j,n] for j,n in enumerate(bounds)], 'Grid and clock differ')
    require([x for x,y in anchors if x%24]==[4139,4143,4146], 'Missing speed keys')
    cuts = table(UHD/'逐拍剪辑表.tsv')
    ids = [r['key'] for r in table(repo/'film/edit/170.tsv')]
    require(len(ids)==len(set(ids))==170 and ids==[r['代号'] for r in cuts if r['代号']], 'Wrong vehicle order')
    require(len(cuts)==194 and all((int(r['源首帧']), int(r['新首帧']), int(r['新结束帧（不含）'])) ==
            (24*j, bounds[j], bounds[j+1]) for j,r in enumerate(cuts)), 'Wrong shot lengths')
    chapters = (UHD/'新版章节.ffmetadata').read_text(encoding='utf-8-sig')
    chapters = re.findall(r'\[CHAPTER\]\nTIMEBASE=1/60\nSTART=(\d+)\nEND=(\d+)\ntitle=([^\n]+)',chapters)
    starts = [int(x[0]) for x in chapters]
    require(len(chapters)==22 and starts[0]==0 and all(a in bounds for a in starts) and
            [int(x[1]) for x in chapters]==starts[1:]+[7004] and starts==sorted(set(starts)), 'Wrong chapters')
    print('Verified 170 vehicles, 194 picture groups, 198 clock anchors, 22 chapters and 7,004 frames')


def check_mix(path):
    with wave.open(str(path),'rb') as wav:
        require((wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getnframes()) ==
                (2,3,48000,5603200), 'Expected 48 kHz, 24-bit stereo PCM WAV with 5,603,200 samples per channel')
        digest = hashlib.sha256(wav.readframes(wav.getnframes())).hexdigest()
    expected = re.search(r"^pcm_id='([0-9a-f]{64})'", (UHD/'package.py').read_text(), re.M)
    require(expected and digest == expected.group(1), 'This is not the P2 final mix')
    print('Verified mix PCM SHA-256', digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True, help='Full MTR-China-Trains source tree including film/emblems')
    parser.add_argument('--check', action='store_true', help='Validate source files plus any supplied inputs, without staging or rendering')
    parser.add_argument('--pack', type=Path, help='Published v1.4.0 MTR 4 Emblems ZIP')
    parser.add_argument('--mix', type=Path, help='Approved P2 WAV mix')
    parser.add_argument('--dovi-tool', help='Path to the local dovi_tool executable')
    parser.add_argument('--work', type=Path, help='New working directory outside the project')
    parser.add_argument('--sky', type=Path, help='Optional previously generated project sky PNG')
    a = parser.parse_args()
    repo = a.repo.resolve(strict=True)
    common, info = common_inputs(repo)
    require(not sys.flags.optimize, 'Use Python without -O or PYTHONOPTIMIZE')
    check_clock(repo)
    if a.pack:
        require(common.sha(a.pack)==info['pack_sha256'], f"Expected {info['pack']} from v1.4.0")
        print('Verified', info['pack'])
    if a.mix:
        check_mix(a.mix)
    if a.sky:
        from PIL import Image
        with Image.open(a.sky) as im:
            require(im.mode=='RGB' and im.size==(8192,1080) and hashlib.sha256(im.tobytes()).hexdigest()
                    ==info['sky_pixel_sha256'], 'Wrong sky pixels')
    if a.dovi_tool or not a.check:
        tool = shutil.which(a.dovi_tool or 'dovi_tool')
        require(tool, 'Provide --dovi-tool or add dovi_tool to PATH')
        if common.sha(Path(tool)) != info['dovi_tool_sha256']:
            print('Local dovi_tool differs from the reference Linux build. Check version 2.3.5.')
    if a.check:
        common.stage_project(repo)
        print('Checks passed. No render started.')
        return
    require(a.work and a.mix and a.pack, 'Staging requires --work, --pack and --mix')
    destination = a.work.resolve()
    require(not destination.exists() and not destination.is_relative_to(repo) and
            not destination.is_relative_to(HERE), 'Use a new working directory outside the archive and repository')
    work = destination/'work'
    render = work/'render'
    project = render/'MTR-China-Trains'
    uhd = render/'uhd-work'
    shutil.copytree(SOURCE, destination, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    common.stage_project(repo, project)
    common.prepare_sky(project, a.sky, info)
    for path in ('logs', 'temp', 'render/input', 'render/retime_lib', 'render/Promo/Prism/SpeedRank'):
        (work/path).mkdir(parents=True, exist_ok=True)
    for path in ('audio','work','bands','cards/words','old/race/frames','old/dash/frames','old/silver/frames'):
        (uhd/path).mkdir(parents=True, exist_ok=True)
    for script in [*uhd.glob('*/run.sh'), *uhd.glob('old/*/run.sh')]:
        (script.parent/'frames').mkdir(exist_ok=True)
    # Do not place uhd-work itself on PYTHONPATH: its motion.py would mask Fine's motion module.
    (render/'retime_lib/retime.py').symlink_to('../uhd-work/retime.py')
    shutil.copyfile(project/'film/edit/170.tsv',render/'Promo/Prism/SpeedRank/170.tsv')
    shutil.copyfile(tool, uhd/'dv/dovi_tool')
    (uhd/'dv/dovi_tool').chmod(0o755)
    shutil.copyfile(a.mix, render/'input/完整版混音.wav')
    subprocess.run([sys.executable,'-B',work/'prepare.py',a.pack.resolve(),project],check=True,cwd=work)
    for name,digest in info['model_inputs'].items():
        require(common.sha(common.child(project,name))==digest, f'Model index differs: {name}')
    subprocess.run([sys.executable,'-B',uhd/'old/coast/build.py'],check=True,cwd=project)
    print('Prepared', info['model'], 'at', destination)
    print('Run bash launch.sh there to render P2.')


if __name__ == '__main__':
    main()
