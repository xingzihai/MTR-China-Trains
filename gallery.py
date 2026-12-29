"""Build the offline viewer after build.py. Run from the repository root.

Models, liveries and inscriptions come from the combined game archive. The
separate series builds supply the scene metadata and WebGL material channels.
The paired comparisons additionally require the original v1.1.1 game ZIP.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
FINE=ROOT/'Fine'
TOOLS=FINE/'All/tools'
PACK=ROOT/'ChinaTrains-All-MTR4-1.21.4.zip'
SERIES=['Rail','Metro','Urban']
RAYJOBS=['exteriors','cabs','interiors','gear','doors']
JOBS=RAYJOBS+['compare','web','guides','selector','archive']
PREVIOUS='a789ac622174e2f015e6d86c7677499a59ab0a0f905b27581d17f0c977b036b7'


def digest(path):
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def run(*cmd):
    print('>',*(str(c) for c in cmd),flush=True)
    subprocess.run([sys.executable,'-Bu',*map(str,cmd)],cwd=ROOT,check=True)


def cards(root):
    raw=(root/'gallery/catalog.js').read_text('utf8')
    return json.loads(raw.split('=',1)[1].strip().rstrip(';'))


def render(a,exe):
    if not a.renderer:
        subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                        TOOLS/'preview.cpp','-o',exe],check=True)
    for name in a.series:
        root=FINE/name
        tools=root/'tools'
        index=cards(root)
        if 'exteriors' in a.steps:
            # Work in moderately sized batches. Release intermediate GPU buffers
            # between groups and let interrupted runs resume frame by frame.
            source=tools/('gallery.py' if name=='Rail' else 'scenes.py')
            cache=root/'gallery/.render'
            cache.mkdir(exist_ok=True)
            stamp=sha256()
            stamp.update((a.hash+str(a.samples)+a.backend).encode())
            for f in [source,tools/'preview.py',TOOLS/'preview.cpp',TOOLS/'lighting.comp',
                      TOOLS/'lighting.py',TOOLS/'photo.py',FINE/'detail/signs.py']:
                stamp.update(f.read_bytes())
            tag=stamp.hexdigest()
            def missing(card):
                file=root/card['image']
                marker=cache/card['key']
                return not (a.resume and file.exists() and marker.exists()
                            and marker.read_text()==tag+digest(file))
            selected=[c for c in index if missing(c)]
            for i in range(0,len(selected),6):
                part=selected[i:i+6]
                run(source,'--renderer',exe,'--samples',a.samples,'--only',*(c['key'] for c in part))
                for card in part:
                    (cache/card['key']).write_text(tag+digest(root/card['image']))
        if 'cabs' in a.steps:
            run(tools/'cabposter.py','--renderer',exe,'--samples',a.inside_samples)
        if 'interiors' in a.steps:
            run(tools/'interiors.py','--renderer',exe,'--samples',a.inside_samples)
        if name=='Urban' and 'gear' in a.steps:
            run(tools/'plate.py','--renderer',exe,'--samples',a.inside_samples)
        if name!='Rail' and 'doors' in a.steps:
            run(tools/'demo.py','--renderer',exe,'--samples',a.door_samples)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--pack',type=Path,default=PACK)
    p.add_argument('--previous',type=Path,help='v1.1.1 ZIP for side by side comparisons')
    p.add_argument('--series',nargs='+',choices=SERIES,default=SERIES)
    p.add_argument('--steps',nargs='+',choices=JOBS,default=JOBS,help='Run the listed tasks in build order')
    p.add_argument('--samples',type=int,default=32,help='Exterior samples per pixel')
    p.add_argument('--inside-samples',type=int,default=40,help='Cab, interior and running gear samples per pixel')
    p.add_argument('--door-samples',type=int,default=20)
    p.add_argument('--resume',action='store_true',help='Reuse previously completed, unchanged exterior batches')
    p.add_argument('--backend',choices=['auto','gpu','cpu'],default='gpu',help='Compute backend for the ray tracer')
    p.add_argument('--renderer',type=Path,help='Use an existing compiled preview.cpp')
    p.add_argument('--out',type=Path,default=ROOT,help='Output directory for the two final downloads')
    a=p.parse_args()
    if min(a.samples,a.inside_samples,a.door_samples)<1:p.error('Sample counts must be positive')
    if 'compare' in a.steps:
        if not a.previous or digest(a.previous)!=PREVIOUS:p.error('The compare step requires the released v1.1.1 game ZIP')
        a.previous=a.previous.resolve()
    a.pack=a.pack.resolve(strict=True)
    a.hash=digest(a.pack)
    a.out=a.out.resolve()
    a.out.mkdir(parents=True,exist_ok=True)
    select=a.out/'MTR-China-Trains-Select.html'
    print('Game ZIP:',a.hash,flush=True)
    os.environ.update(MTR_PREVIEW_PACK=str(a.pack),MTR_GALLERY_RENDERER=a.backend)
    for var,num in [('OMP_NUM_THREADS',2),('OPENBLAS_NUM_THREADS',1),('MKL_NUM_THREADS',1),
                    ('NUMEXPR_NUM_THREADS',1),('MTR_RAY_BATCH',49152),('MTR_GPU_REST',.21),
                    ('EGL_PLATFORM','surfaceless')]:
        os.environ.setdefault(var,str(num))
    if set(RAYJOBS).intersection(a.steps):
        with TemporaryDirectory(prefix='mtr-gallery-') as d:
            render(a,a.renderer.resolve(strict=True) if a.renderer else Path(d)/'preview')
    if 'compare' in a.steps:
        run(TOOLS/'compare.py',a.previous,a.pack,'--only',*a.series)
    for name in a.series:
        tools=FINE/name/'tools'
        if 'web' in a.steps:run(tools/'viewer_data.py','--pack',a.pack)
        if 'guides' in a.steps:run(tools/'guide.py')
    if 'selector' in a.steps:
        run(TOOLS/'select_pack.py','--source',a.pack,'--page',select)
    if 'archive' in a.steps:
        run(TOOLS/'package_gallery.py',a.out/'MTR-China-Trains-Gallery.zip','--selector',select,'--pack',a.pack)


if __name__=='__main__':main()
