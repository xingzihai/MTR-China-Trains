"""Xiamen Line 1 cab glass. The number plates keep their original digits.
2017 Xinhua photograph https://www.xinhuanet.com/english/2017-12/31/c_136863258_2.htm
White M and red chevron traced from the Xiamen rail app icon:
https://apps.apple.com/cn/app/id1320551178
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from PIL import Image

ART = [
    (0, [(7, 14), (0, 30), (0, 382), (5, 395), (14, 405), (30, 412), (101, 412), (101, 280), (101, 133), (181, 206), (256, 140), (104, 4), (93, 0), (30, 0), (17, 5)],
     [(13, 14, 0), (13, 0, 1), (13, 1, 2), (13, 2, 3), (13, 3, 4), (13, 4, 5), (13, 5, 6), (13, 6, 7), (13, 7, 8), (13, 8, 9), (13, 9, 10), (13, 10, 11), (13, 11, 12)]),
    (0, [(256, 140), (330, 206), (410, 133), (410, 280), (410, 412), (481, 412), (494, 407), (504, 398), (511, 382), (511, 30), (506, 17), (497, 7), (481, 0), (418, 0), (407, 4)],
     [(13, 14, 0), (13, 0, 1), (13, 1, 2), (13, 2, 3), (13, 3, 4), (13, 4, 5), (13, 5, 6), (13, 6, 7), (13, 7, 8), (13, 8, 9), (13, 9, 10), (13, 10, 11), (13, 11, 12)]),
    (1, [(101, 280), (101, 412), (256, 273), (410, 412), (410, 280), (330, 206), (256, 140), (181, 206)],
     [(6, 7, 0), (6, 0, 1), (6, 1, 2), (6, 2, 3), (6, 3, 4), (6, 4, 5)]),
]

def _patch(raw, is_head, red):
    chunks=raw.split(b'\ng ')
    header=chunks[0].splitlines()
    def table(key):
        return [None]+[tuple(map(float,r.split()[1:])) for r in header if r.startswith(key+b' ')]
    xyz,uv,norm=[table(kind) for kind in (b'v',b'vt',b'vn')]
    verts,tex=[],[]
    def pos(x,y,z):
        verts.append(f'v {x:.7f} {y:.7f} {z:.7f}'.encode())
        return len(xyz)+len(verts)-1
    def pixel(x,y):
        tex.append(f'vt {x/4096:.10f} {1-y/2400:.10f}'.encode())
        return len(uv)+len(tex)-1
    group,=[i for i,g in enumerate(chunks) if g.startswith(b'body\n')]
    lines=chunks[group].splitlines()
    tile={i for i,(u,v) in enumerate(uv[1:],1)
          if 1858.999<u*4096<2468.001 and 2276.999<(1-v)*2400<2390.001}
    remap={}
    count=0
    for i,line in enumerate(lines):
        if not line.startswith(b'f '):continue
        refs=[tuple(map(int,p.split(b'/')))for p in line.split()[1:]]
        if not all(t in tile for v,t,n in refs):continue
        cells=[]
        for v,t,n in refs:
            x,y,z=xyz[v]
            sign=1 if x>0 else -1
            assert norm[n]==(sign,0.,0.) and abs(abs(x)-1.4088056)<.00001
            assert abs(abs(y-2.962)-.074)<.00001
            if abs(4096*uv[t][0]-1859)<.001:
                if (v,t) not in remap:
                    remap[v,t]=(pos(x,y,z-sign*.798*160/609),pixel(1859+160,2400*(1-uv[t][1])))
                v,t=remap[v,t]
            cells.append(f'{v}/{t}/{n}')
        lines[i]=('f '+' '.join(cells)).encode()
        count+=1
    if count!=4 or len(remap)!=4:raise ValueError(('Xiamen plates',count,len(remap)))
    if is_head:
        paint=(pixel(788.5,880.5),pixel(*red))
        for s in (-1,1):
            n=norm.index((s,0.,0.))
            for ink,points,triangles in ART:
                ids=[pos(s*1.4216,2.515+(206-y)*.425/511,7.940-s*(x-255.5)*.425/511) for x,y in points]
                for a,b,c in triangles:
                    lines.append(('f '+' '.join(f'{ids[j]}/{paint[ink]}/{n}'for j in (a,b,c))).encode())
    chunks[group]=b'\n'.join(lines)
    for prefix,rows in ((b'vt ',tex),(b'v ',verts)):
        end=max(i for i,r in enumerate(header) if r.startswith(prefix))+1
        header[end:end]=rows
    chunks[0]=b'\n'.join(header)
    return b'\ng '.join(chunks)


def apply(vs, read, write):
    by_id={v['id']:v for v in vs}
    root='assets/mtr/cnmetro/'
    with Image.open(BytesIO(read(root+'citymap8.png'))) as im:
        assert im.size==(4096,2400)
        assert min(im.getpixel((788,880))[:3])>245
        # Prefer a solid swatch within the otherwise-hidden updated M tile.
        # For standalone 1.3.0 tests use the existing deep-red paint sample.
        for x,y in ((1932,2329),(2168,1641)):
            r,g,b=im.getpixel((x,y))[:3]
            if r>160 and g<60 and b<80:
                red=(x+.5,y+.5)
                break
        else:raise ValueError('No red sample in Xiamen atlas')
    counts={}
    for part in ('head','mid','pan'):
        name='xm1_'+part
        info=by_id['cmetro_'+name]['models'][0]
        assert info['modelResource']=='mtr:cnmetro/'+name+'.obj'
        assert info['textureResource']=='mtr:cnmetro/citymap8.png'
        path=root+name+'.obj'
        old=read(path)
        patched=_patch(old,part=='head',red)
        write(path,patched)
        counts[name]=(old.count(b'\nf '),patched.count(b'\nf '))
    return counts
