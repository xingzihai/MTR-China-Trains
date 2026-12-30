#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Validate the published source tree. Prepare a *new*, separate render directory."""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys

HERE = Path(__file__).resolve().parent
def require(test, reason):
    if not test:
        raise SystemExit(str(reason))

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def child(root, name):
    path = root / name
    require(not Path(name).is_absolute() and path.resolve().is_relative_to(root.resolve()), f'Unsafe path: {name}')
    return path

def verify_bundle():
    for line in (HERE / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        require(sha(child(HERE, name)) == digest, f'Bad or missing archive member: {name}')

def stage_project(repo, dest=None):
    # Copy only the actual inputs. Do not carry over untracked local models,
    # film masters, stale measurements or any Git administrative data.
    with (HERE / 'manifests/project.tsv').open(encoding='utf-8') as fp:
        rows = list(csv.DictReader(fp, delimiter='\t'))
    for row in rows:
        name = row['path']
        root = repo if row['source'] == 'git' else HERE / 'assets'
        path = child(root, name)
        require(path.is_file() and not path.is_symlink(), f'Missing source: {name}')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row['sha256']:
            raw = raw.replace(b'\r\n', b'\n')
        require(hashlib.sha256(raw).hexdigest() == row['sha256'], f'Wrong release file: {name}')
        if dest:
            target = child(dest, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
    print(f'Checked {len(rows)} project inputs')

def prepare_sky(project, supplied, info):
    # Use the project generator only on an actual restore, never during --check.
    from PIL import Image
    sky = project / 'Promo/Velocity/source/sky.png'
    generator = sky.with_name('make.py')
    require(sha(generator)==info['sky_generator_sha256'], 'Wrong Velocity generator')
    if supplied:
        shutil.copyfile(supplied.resolve(strict=True), sky)
    else:
        subprocess.run([sys.executable, '-B', generator], cwd=sky.parent, check=True)
    with Image.open(sky) as im:
        require(im.mode=='RGB' and im.size==(8192,1080) and
                hashlib.sha256(im.tobytes()).hexdigest()==info['sky_pixel_sha256'],
                'Environment pixels differ. Check Pillow and NumPy, or supply the reference --sky PNG.')

def command(args, **kw):
    return subprocess.run(args, check=True, **kw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True, help='Full source checkout at the commit listed in VERSION.json')
    parser.add_argument('--pack', type=Path, help='Published MTR 4 Emblems ZIP')
    parser.add_argument('--master', type=Path, help='Original 170-train UHD MP4. Only audio is used.')
    parser.add_argument('--dovi-tool', default='dovi_tool', help='Path to the local executable')
    parser.add_argument('--work', type=Path, default=HERE.parent / 'emblems-original-score')
    parser.add_argument('--sky', type=Path, help='Optional original 8192x1080 Velocity environment PNG')
    parser.add_argument('--check', action='store_true', help='Validate the archive and source tree only, without writing any files')
    a = parser.parse_args()
    verify_bundle()
    info = json.loads((HERE/'VERSION.json').read_text())
    repo = a.repo.resolve()
    if a.check:
        stage_project(repo)
        print('Source checks passed. No render started.')
        return
    require(a.pack and a.master, 'Please specify --pack and --master')
    require(info['audio_edition']=='original-score' and info['model']=='v1.4.0 Emblems','Unexpected archive version')
    require(not sys.flags.optimize, 'Do not disable assertions')
    pack, master = a.pack.resolve(strict=True), a.master.resolve(strict=True)
    require(sha(pack) == info['pack_sha256'], 'Use the exact published MTR 4 asset named in VERSION.json')
    require(sha(master)==info['audio_source_file_sha256'], 'Please use the unmodified v1.2.1 UHD master for the original score')
    tool = shutil.which(a.dovi_tool)
    require(tool, 'Missing dovi_tool')
    if sha(Path(tool)) != info['dovi_tool_sha256']:
        print('Notice: local dovi_tool differs from the reference Linux binary. Check its version.')
    dest = a.work.resolve()
    require(not dest.exists() and not dest.is_relative_to(repo) and not dest.is_relative_to(HERE),
            'Choose a new work directory outside both the archive and the checkout')
    work = dest/'work'
    render = work/'render'
    uhd = render/'uhd-work'
    project = render/'MTR-China-Trains'
    dest.mkdir(parents=True)
    print('Work directory:', dest)
    stage_project(repo, project)
    shutil.copytree(HERE/'source', dest, dirs_exist_ok=True)
    prepare_sky(project, a.sky, info)
    (work/'logs').mkdir()
    (render/'input').mkdir()
    (render/'input'/'audio-source.mp4').symlink_to(master)
    speed = render/'Promo/Prism/SpeedRank'
    speed.mkdir(parents=True)
    shutil.copyfile(project/'film/edit/170.tsv',speed/'170.tsv')
    for sub in ('audio','bands','work','cards/words','old/race/frames','old/dash/frames','old/silver/frames'):
        (uhd/sub).mkdir(exist_ok=True,parents=True)
    for script in [*uhd.glob('*/run.sh'), *uhd.glob('old/*/run.sh')]:
        (script.parent/'frames').mkdir(exist_ok=True)
    shutil.copyfile(tool, uhd/'dv/dovi_tool')
    (uhd/'dv/dovi_tool').chmod(0o755)
    command([sys.executable,'-B',work/'prepare.py',pack,project])
    for name,digest in info['model_inputs'].items():
        require(sha(child(project,name)) == digest, f'Prepared model index differs: {name}')
    audio = uhd/'audio/170.m4a'
    command(['ffmpeg','-nostdin','-v','error','-threads','1','-i',master,
             '-map','0:a:0','-c:a','copy',audio])
    pcm = command(['ffmpeg','-nostdin','-v','error','-threads','1','-i',audio,
                   '-map','0:a:0','-c:a','pcm_s24le','-f','hash','-hash','sha256','-'],
                  capture_output=True,text=True).stdout.strip().split('=')[-1].lower()
    require(pcm == info['audio_pcm_sha256'], 'The audio track differs from the published lossless source')
    print('Inputs ready. Run bash launch.sh from', dest)
if __name__ == '__main__':
    main()
