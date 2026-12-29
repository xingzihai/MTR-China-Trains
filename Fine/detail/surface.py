"""Send an indexed mesh to the native surface baker, once per OBJ.

Only the build uses a C++ compiler. The published pack contains standard
Wavefront data, original MTR names and texture pages, with no executable code.
"""
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import struct
import subprocess
import numpy as np


@lru_cache(maxsize=1)
def compiler():
    tmp=TemporaryDirectory(prefix='china-trains-detail-')
    exe=Path(tmp.name)/'bake'
    subprocess.run([os.getenv('CXX','g++'),'-std=c++17','-O3','-ffp-contract=off',
                    '-fopenmp',str(Path(__file__).with_suffix('.cpp')),'-o',str(exe)],check=True)
    return tmp,exe


def write(mesh,path):
    a=mesh.atlas
    _,exe=compiler()
    casings=[]
    for x,y,z,s in mesh.terminals:
        from .cabtrim import lining
        from .parts import tile
        series=mesh.profile.get('series')
        swatch=tile(mesh,'liner',lining,series=='heritage',series=='express')
        colours=[mesh._id(mesh.vt,p) for p in swatch]
        # A terminal faces inwards. Move back from it to the driver's eye.
        casings.append(struct.pack('<4d4I',x-s*.055,2.59,z+s*.843,-s,*colours))
    data=[struct.pack('<6I',len(mesh.v),len(mesh.vt),len(mesh.vn),len(mesh.groups),a.width,a.height)]
    for v in (mesh.v,mesh.vt,mesh.vn):
        data.append(np.asarray(list(v),dtype='<f8').tobytes())
    for name,faces in mesh.groups.items():
        raw=name.encode('ascii')
        data.extend((struct.pack('<2I',len(raw),len(faces)),raw,
                     np.asarray(faces,dtype='<i4').tobytes()))
    from .enamel import prepare
    response=prepare(mesh)
    data.append(struct.pack('<I',len(response)))
    for rec in response:data.append(struct.pack('<I4d',*rec))
    data.append(struct.pack('<I',len(casings)))
    data.extend(casings)
    env=dict(os.environ)
    env.setdefault('OMP_NUM_THREADS','2')
    result=subprocess.run([str(exe)],input=b''.join(data),stdout=subprocess.PIPE,
                          check=True,env=env).stdout
    path.write_bytes(result)
    print(f'{path.stem:24} {len(mesh.groups):3} groups {result.count(b"f "):6} triangles')
