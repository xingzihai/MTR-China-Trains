# SPDX-License-Identifier: AGPL-3.0-only
"""Correct six front panels against same-series photographs.

All changes refer to isolated UV islands on cnurban/fleet{4,5}, in the
Precision base. The dimensions below are local metres and atlas pixels.
Photo sources for the traces are recorded with the audit. No photograph
is packed. The Suzhou material differs between PM067 and PM089.
"""
from io import BytesIO
from PIL import Image, ImageDraw, ImageFilter
from detail.urban_marks import mark, _path

ROOT = 'assets/mtr/cnurban/'
OLD = dict(wht=(8,2242,639,2355),whc=(2191,1347,2451,1414),
           sy=(2273,1601,2397,1654),ha=(2549,1601,2673,1654),
           szu1=(1748,1599,1912,1652),szu2=(1369,1601,1533,1654))
WHT_ID = 1536,1507,1761,1560
NEW = dict(ha=(517,101,625,185),szu2=(637,101,909,185))
LZ = Image.Resampling.LANCZOS


def optic():
    # Wuhan transport authority, W020231128634449041101.jpg (3000x2134).
    # Four fitted cubic outlines from the fascia at (807,1579)-(859,1634).
    artwork = Image.new('RGBA',(520,550))
    pen=ImageDraw.Draw(artwork)
    def fill(ink,p,*steps):
        pen.polygon([(round(10*x),round(10*y)) for x,y in _path(p,*steps)],fill=ink)
    green,blue='#2cd4b8','#82d9ff'
    fill(green,(2,24),(3,14,12,4,21,2),(31,0,39,3,45,10),
         (35,17),(26,11,11,12,2,24))
    fill(blue,(1,27),(5,21,12,16,19,16),(8,29,15,50,34,51),
         (18,58,0,44,1,27))
    fill(blue,(37,23),(46,16),(52,23,52,34,46,42),(46,34,42,27,37,23))
    fill(green,(22,46),(30,44,36,39,41,32),(44,36,45,41,44,44),
         (39,50,29,51,22,46))
    return artwork


def artwork(k,tile):
    if k=='wht':
        sign=Image.new('RGBA',(631,113))
        # Keep the original bilingual wording, in the original reading order.
        sign.alpha_composite(optic().resize((168,111),LZ),(0,1))
        for r,d in [((150,4,575,77),(188,22,594,76)),((126,80,615,108),(186,79,597,96))]:
            a=tile.crop(r).getchannel('R').point(lambda x:max(0,min(255,(x-57)*255/195)))
            a=a.resize((d[2]-d[0],d[3]-d[1]),LZ)
            sign.paste((242,249,255,255),d,a)
        return sign
    if k=='ha':
        a=mark(k,'f1f4fb',500)
        return a.crop(a.getbbox())
    if k=='szu2':
        a=mark(k,'78cde9',560)
        green=mark(k,'a1cf64',560,_green=True)
        a=Image.alpha_composite(a,green)
        a.putalpha(a.getchannel('A').filter(ImageFilter.MinFilter(5)))
        return a.crop(a.getbbox())
    # Preserve the car number of the model and remove the painted rectangle.
    a=tile.getchannel('R').point(lambda x:max(0,min(255,(x-41)*255/192)))
    number=Image.new('RGBA',a.size,(25,35,42) if k=='szu2_num' else (244,245,238))
    a=a.filter(ImageFilter.MinFilter(5 if k=='sy' else 3))
    number.putalpha(a)
    return number


def patch_texture(im,k):
    dest=NEW.get(k,OLD[k])
    tile=im.crop(OLD[k])
    if k!='ha':
        l,t,r,b=OLD[k]
        im.paste((0,0,0,0),(l-3,t-3,r+3,b+3))
    if k=='szu2':
        im.paste(artwork('szu2_num',tile),OLD[k])
    symbol=artwork(k,tile)
    w,h=dest[2]-dest[0],dest[3]-dest[1]
    if k in NEW:
        # Protect the two narrow ribbons and keep their outside edges separate.
        im.paste((0,0,0,0),(dest[0]-4,dest[1]-4,dest[2]+4,dest[3]+4))
        out=Image.new('RGBA',(w,h))
        out.alpha_composite(symbol.resize((w-6,h-6),LZ),(3,3))
    else:
        out=symbol.resize((w,h),LZ)
    im.paste(out,dest)


def position(k,u,v):
    # Offset from the sampled front skin, following its slope and radius.
    if k=='wht':
        x,y=.492*(u-.5),1.479-.143*v
        return x,y,4.052-.282*(y-1.4)
    if k=='sy':
        x,y=.480+.308*(u-.5),1.422-.131*v
        return x,y,5.720-.258*(y-1.354)-.169*(x-.480)
    if k=='ha':
        x,y=.334*(u-.5),1.491-.248*v
        return x,y,4.696-.189*(y-1.367)-.017*x*x
    if k=='szu2':
        x,y=.891*(u-.5),1.494-.275*v
        return x,y,3.943-.119*(y-1.356)-.094*abs(x)-.075*x*x
    raise ValueError(k)


def patch_mesh(k,data):
    lines=data.decode().splitlines()
    rows={p:[i for i,line in enumerate(lines) if line.startswith(p+' ')] for p in ('v','vt','vn')}
    height=2368 if k.startswith('wh') else 2496
    uv=[None]+[(float(lines[i].split()[1])*4096,(1-float(lines[i].split()[2]))*height)
                for i in rows['vt']]
    faces={i:[tuple(map(int,f.split('/'))) for f in line[2:].split()]
           for i,line in enumerate(lines) if line.startswith('f ')}
    def island(box,n,discard=False):
        a,b,c,d=box
        ids={i for i,t in enumerate(uv) if t and a-.01<=t[0]<=c+.01 and b-.01<=t[1]<=d+.01}
        matched=[i for i,face in faces.items() if all(t in ids for _,t,_ in face)]
        if len(matched)!=n:raise ValueError((k,box,len(matched),n))
        points={p:t for i in matched for p,t,_ in faces[i]}
        if any((p in points or t in ids) for i,tri in faces.items() if i not in matched for p,t,_ in tri):
            raise ValueError('Shared UV island: '+k)
        if discard:
            for i in matched:lines[i]=''
            return
        for p,t in points.items():
            u,v=(uv[t][0]-a)/(c-a),(uv[t][1]-b)/(d-b)
            x,y,z=position(k,u,v)
            lines[rows['v'][p-1]]='v %.7f %.7f %.7f'%(x,y,z)
            if k in NEW:
                l,r0,r,b0=NEW[k]
                lines[rows['vt'][t-1]]='vt %.10f %.10f'%((l+(r-l)*u)/4096,1-(r0+(b0-r0)*v)/height)
    island(OLD[k],16 if k in ('ha','szu1','szu2') else 2,discard=k in ('whc','szu1'))
    if k=='wht':island(WHT_ID,2,True)
    if k in ('szu1','szu2'):
        # Port and starboard numbers below the cab windows, in original UVs.
        l,t,r,b=OLD[k]
        zv=1.845 if k=='szu1' else 1.654
        yv=.872 if k=='szu1' else .848
        headers=[];decals=[]
        for j,s in enumerate((1,-1)):
            headers.append('vn %d 0 0'%s)
            idx=[]
            for h,(u,v) in enumerate(((0,1),(1,1),(1,0),(0,0))):
                delta=j*4+h+1
                headers.append('v %.5f %.5f %.5f'%(s*1.426,yv+(.5-v)*.121,zv+s*(.5-u)*.324))
                headers.append('vt %.10f %.10f'%((r if u else l)/4096,1-(b if v else t)/height))
                idx.append('%d/%d/%d'%(len(rows['v'])+delta,len(rows['vt'])+delta,len(rows['vn'])+j+1))
            decals.extend('f '+' '.join(idx[i] for i in tri) for tri in ((0,1,2),(0,2,3)))
        g=lines.index('g body')
        first=next(i for i in range(g+1,len(lines)) if lines[i].startswith('f '))
        lines[first:first]=decals
        for token in ('vn','vt','v'):
            offset=rows[token][-1]+1
            lines[offset:offset]=[h for h in headers if h.startswith(token+' ')]
    return ('\n'.join(l for l in lines if l)+'\n').encode()


def apply(vs,read,write):
    for f,keys in ((4,('wht','whc')),(5,('sy','ha','szu1','szu2'))):
        atlas=ROOT+'fleet%d.png'%f
        with Image.open(BytesIO(read(atlas))) as source:
            im=source.convert('RGBA')
        if im.size!=(4096,2368 if f==4 else 2496):raise ValueError(atlas)
        for k in keys:
            obj=ROOT+k+'_head.obj'
            write(obj,patch_mesh(k,read(obj)))
            if k!='whc':patch_texture(im,k)
        out=BytesIO()
        im.save(out,'PNG',compress_level=3)
        write(atlas,out.getvalue())
        im.close()
    return 'trams: updated six isolated nose panels and both Suzhou cab-side numbers'
