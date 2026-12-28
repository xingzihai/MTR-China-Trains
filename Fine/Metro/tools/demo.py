"""Render an actual door pair using displacements from the installed MTR jar."""
from pathlib import Path
import os, subprocess, json, argparse, tempfile
from io import StringIO
import numpy as np
import preview
from scenes import track

ROOT=preview.ROOT
MODELS=['cd3','ly1','bj1']

def render_door(key,renderer,curve,output,preview_only):
    stock=json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text('utf8'))['vehicles']
    v=next(c for c in stock if c['id']=='cmetro_'+key+'_mid')
    model=v['models'][0]
    obj=preview.resource(model['modelResource'])
    prop=preview.resource(model['modelPropertiesResource'])
    props=json.loads(prop.read_text())
    leaves={p['names'][0]:p for p in props['parts'] if p['names'][0].startswith('door_r1_')}
    assert len(leaves)==2
    tris,atlas=preview.train({v['id']:v},[v['id']])
    tris[:,2:15:5]+=v['length']/2
    groups={k:[] for k in leaves}
    idx=0
    current=None
    for line in obj.read_text().splitlines():
        if line.startswith('g '): current=line[2:]
        if line.startswith('f ') and not current.startswith(('hit_','ref_','tail','cabopen')):
            marker=current.replace('pane_','door_')
            if marker in groups: groups[marker].append(idx)
            idx+=1
    ends=[tris[g,2:15:5] for g in groups.values()]
    anchor=(min(e.min() for e in ends)+max(e.max() for e in ends))*.5
    tris[:,2:15:5]-=anchor
    scene=preview.Scenery(1)
    track(scene,False,False,True)
    b=scene.box
    b(6.06,.477,0,9.,1.03,32,(139,152,163))
    b(1.68,.995,0,.214,.019,32,(240,181,45))
    b(1.841,.993,0,.056,.018,32,(248,249,248))
    for j in range(-16,17):
        b(4.21,.99,j,4.65,.015,.019,(82,123,136))
        for k in range(6):b(2.001+.033*k,1.008,j,.016,.013,.978,(224,211,163))
    b(-3.8,2.08,0,.11,4.94,42,(182,191,197))
    rgb=tuple(bytes.fromhex(v['color']))
    b(-3.7,2.218,0,.12,.265,42,rgb)
    for i in range(-15,15):
        b(-3.731,2.5,i,.03,4,.015,(97,103,107))
    eye=np.array((5.18,2.111,.913))
    target=np.array((1.38,1.995,-.012))
    sky=((.93,.21,.26),(223,239,248),(127,167,211),(.565,.548,.527))
    for j,(dx,dz) in enumerate(curve):
        if preview_only and j not in (0,len(curve)-1):continue
        posed=tris.copy()
        for leaf,g in groups.items():
            posed[g,0:15:5]+=dx
            posed[g,2:15:5]-=dz*leaves[leaf]['doorZMultiplier']/16
        frame=preview.draw(renderer,720,432,4 if preview_only else 14,eye,target,58,sky,posed,atlas,scene)
        frame.save(output/f'{key}_{j:02d}.jpg',quality=92,subsampling=0,optimize=True)
    atlas.close()
    preview.obj.cache_clear()
    print('Done',key,flush=True)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--only',nargs='+',default=MODELS)
    cli.add_argument('--renderer',type=Path)
    cli.add_argument('--test',type=Path)
    args=cli.parse_args()
    os.environ.setdefault('OMP_NUM_THREADS','5')
    output=args.test or ROOT/'gallery'/'doors'
    output.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as folder:
        renderer=args.renderer or Path(folder)/'renderer'
        if not args.renderer:
            subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-std=c++17',
                Path(__file__).with_name('preview_render.cpp'),'-o',renderer],check=True)
        curve=np.loadtxt(StringIO(subprocess.check_output([Path(__file__).with_name('check_mtr.sh'),'--curve'],text=True)))
        assert len(curve)==25 and curve[-1,1]==1 and curve[0,1]==0
        for key in args.only:
            render_door(key,renderer,curve,output,args.test is not None)

if __name__=='__main__':main()
