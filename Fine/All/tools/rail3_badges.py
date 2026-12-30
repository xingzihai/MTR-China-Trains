# SPDX-License-Identifier: AGPL-3.0-only
"""Deduplicate CRH5A and CRH6A cab branding, preserving the existing wing/CRH art.

Both sides share one mesh in the position table. Keep the UV-mapped patch and
remove only the three geometric rays originally designed for a text-only tile.
The complete mark uses the space previously occupied by both sets of rays.
"""
import hashlib

# Group number, triangle count to remove, offset of surviving triangle pair,
# new Z centre, width and height in metres. Both sides share these vertices.
LAYOUT = {
    'crh5a': (35, 30, 0, 8.491, .604, .255),
    'crh6a': (27, 27, 27, 7.838, .580, .249),
}
PINS = {
    'crh5a_head':'7d5f295eb79a864816b5a8654abbf25afc035f00718d3eb1e2eee540eea97467',
    'crh5a_tail':'1746a3e0b0051cf7090d13f456b180cfd04b14526d6068962c3e3050b23825ae',
    'crh6a_head':'33642a6a79a9718c5f6a025b3a62af18713f93843f2766876d723b4d24ad3711',
    'crh6a_tail':'33642a6a79a9718c5f6a025b3a62af18713f93843f2766876d723b4d24ad3711',
}

def patch(name, obj):
    group,count,offset,mid,width,height = LAYOUT[name.split('_')[0]]
    parts = obj.split(b'\ng ')
    prefix = ('repeat_body_%d\n'%group).encode()
    index, = [i for i,p in enumerate(parts) if p.startswith(prefix)]
    raw = parts[index]
    if hashlib.sha256(raw).hexdigest()!=PINS[name]:
        raise ValueError('Unexpected CRH artwork in '+name)
    title,mtl,*faces = raw.split(b'\n')
    keep = faces[offset:offset+2]
    if len(faces)!=count+2:
        raise ValueError('Unexpected ray count in '+name)
    parts[index] = b'\n'.join([title,mtl,*keep])
    keys = sorted({int(p.split(b'/')[0]) for f in keep for p in f.split()[1:]})
    lines = parts[0].split(b'\n')
    v0 = next(i for i,s in enumerate(lines) if s.startswith(b'v '))-1
    values = [lines[v0+i].split() for i in keys]
    if len(keys)!=4 or any(tag!=b'v' for tag,x,y,z in values):
        raise ValueError('Unexpected logo quad in '+name)
    cy = sum(float(v[2]) for v in values)/4
    cz = sum(float(v[3]) for v in values)/4
    for i,(tag,x,y,z) in zip(keys,values):
        yy = cy+(height/2 if float(y)>cy else -height/2)
        zz = mid+(width/2 if float(z)>cz else -width/2)
        lines[v0+i] = b'v %s %.6f %.6f'%(x,yy,zz)
    parts[0] = b'\n'.join(lines)
    return b'\ng '.join(parts)

def apply(vs,read,write):
    for name in PINS:
        path = 'assets/mtr/cnrail/'+name+'.obj'
        write(path,patch(name,read(path)))
    return {'CRH single wing cab decals':8,'removed duplicate triangles':114}
