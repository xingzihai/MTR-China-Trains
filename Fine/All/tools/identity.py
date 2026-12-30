"""Apply the fleet identity pass to the exact published MTR 4 source mesh set."""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import Counter, defaultdict
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse, hashlib, json, math, sys, struct
from PIL import Image
import numpy as np
FINE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(FINE))
from detail.identity import MAKERS, L, plate, print_panel, shoulder

from finish import resolution, move_uv, adjust, DISPLAYS, dot_panel

BASE='7a4eea42b79311fac8f241ebd59885d4d4826f8dd722ac7340a53bddb2482cb3'
INDEX='assets/mtr/mtr_custom_resources.json'
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def path(resource):
    return 'assets/'+resource.replace(':','/',1)

def inset(im,box,tile):
    x,y,r,b=box
    scaled=tile.resize((r-x,b-y),L)
    im.paste(Image.fromarray(np.pad(np.asarray(scaled),((5,5),(5,5),(0,0)),mode='edge')),(x-5,y-5))

def texture(data,d,serial,seen):
    im=Image.open(BytesIO(data)).convert('RGBA')
    margin=d['size'][2]
    if margin:
        ext=Image.new('RGBA',(im.width,im.height+margin),(225,229,232,255))
        ext.paste(im)
        im=ext
    if d['sheet']=='fleet1.png':
        # Two enamel colours on the extension strip. No new render material.
        y=d['size'][1]+65
        for x,col in [(3980,(194,22,49)),(4010,(115,18,32))]:
            im.paste(col+(255,),(x-10,y-10,x+10,y+10))
    if d['sheet']=='mainline.png':
        # Match the pale band behind the SS8 cab number, retaining the
        # original subscript numeral and the anti-aliased red paint.
        box=(3526,2998,3816,3051)
        pixels=np.asarray(im.crop(box)).astype(float)
        mask=np.clip((pixels[:,:,1]-40)/(244-40),0,1)
        backing=np.linspace([231,226,209],[228,222,206],53)[:,None,:]
        pixels[:,:,:3]+=(backing-[252,244,223])*mask[:,:,None]
        inset(im,box,Image.fromarray(np.clip(np.rint(pixels),0,255).astype('uint8')))
    for bounds,text in DISPLAYS.get(d['sheet'],[]):
        x,y,r,b=bounds
        inset(im,bounds,dot_panel(text,r-x,b-y))
    for box,k,name,sym,aspect,ids,paint in d['print']:
        dest=d['hd'].get(tuple(box),box)
        size=(dest[2]-dest[0],dest[3]-dest[1])
        art,graphic=print_panel(im.crop(box),k,name,sym,aspect,paint,size)
        inset(im,dest,art)
        for cid in ids:seen[cid].add('graphic' if graphic else 'type')
    for box,k,rows in d['plates']:
        code=serial.get(k,k.upper())
        dst=box or d['new'][k]
        dst=d['hd'].get(tuple(dst),dst)
        size=dst[2]-dst[0],dst[3]-dst[1]
        art=plate(k,code,im.crop(box) if box else None,size)
        inset(im,dst,art)
        for row in rows:
            seen[row[0]].add('plate')
            if k in MAKERS:seen[row[0]].add('maker')
    for k,box in d['ink'].items():inset(im,box,shoulder(k))
    out=BytesIO()
    im.save(out,'PNG',compress_level=3)
    return out.getvalue()

def paint_atlas(source,name,d,serial):
    with ZipFile(source) as z:original=z.read(name)
    seen=defaultdict(set)
    return texture(original,d,serial,seen),dict(seen)

def layout(z,db):
    changes=defaultdict(list)
    for t,d in db.items():
        with z.open(t) as f:W,H=struct.unpack('>II',f.read(24)[16:24])
        extra=sum(not b for b,k,r in d['plates'])
        margin=128 if extra or d['shoulder'] else 0
        assert W==4096 and H+margin<=4096
        d.update(new={},ink={},size=(W,H,margin),sheet=Path(t).name)
        # New texture strip goes BELOW the baked atlas. Keep all source pixels.
        for b,k,rows in d['plates']:
            if not b:
                step=min(286,W//extra)
                x=10+len(d['new'])*step
                width=min(262,step-22)
                b=d['new'][k]=[x,H+12,x+width,H+12+round(width*.348)]
                style='add'
            else:style='rim'
            for cid,g,*pose in rows:changes[cid].append((g,pose,b,style))
        for cid,g,*pose in d['shoulder']:
            k=cid.split('_')[1]
            if k not in d['ink']:
                x=12+len(d['ink'])*554
                assert x+536<W and not extra
                d['ink'][k]=[x,H+10,x+528,H+92]
            changes[cid].append((g,pose,d['ink'][k],'ink'))
        resolution(d,W,H)
        for box,key,rows in d['plates']:
            for cid,*_ in rows:
                changes[cid]=[(g,pose,d['hd'].get(tuple(rect),rect),style)
                              for g,pose,rect,style in changes[cid]]
    return changes

def mesh(raw,d,items,cid):
    size=d["size"]
    W,H,margin=size
    if not items and not margin:return raw
    head,*groups=raw.split(b'\ng ')
    p,tail=head.split(b'\nvt ',1)
    t,n=tail.split(b'\nvn ',1)
    p,groups=adjust(cid,p,t,groups,size)
    t=move_uv(t,size,d['hd'])
    vp,vt,vn=p.count(b'\nv '),t.count(b'\nvt ')+1,n.count(b'\nvn ')+1
    P,T,N=[],[],[]
    faces=defaultdict(list)
    pos,tex,norm={},{},{}
    def index(record,cache,values,offset,fmt):
        if record not in cache:
            values.append(fmt%record)
            cache[record]=len(values)+offset
        return cache[record]
    for group,(x,y,z,w,h),box,style in items:
        s=1 if x>0 else -1
        def poly(vertices,pixels,world=False):
            pts=vertices if world else [(x+s*depth,y+b,z-s*a) for a,b,depth in vertices]
            a,b,c=pts[:3]
            i,j,k=[q-r for q,r in zip(b,a)]
            l,m,o=[q-r for q,r in zip(c,a)]
            cross=(j*o-k*m,k*l-i*o,i*m-j*l)
            length=math.hypot(*cross)
            normal=tuple(round(q/length,7) for q in cross)
            ni=index(normal,norm,N,vn,b'\nvn %.7f %.7f %.7f')
            f=[]
            for v,(u,q) in zip(pts,pixels,strict=True):
                vi=index(v,pos,P,vp,b'\nv %.7f %.7f %.7f')
                ti=index((u/W,1-q/(H+margin)),tex,T,vt,b'\nvt %.9f %.9f')
                f.append(b'%d/%d/%d'%(vi,ti,ni))
            for j in range(1,len(f)-1):faces[group].append(b'\nf '+b' '.join((f[0],f[j],f[j+1])))
        corners=[(-1,1),(-1,-1),(1,-1),(1,1)]
        X,Y,R,B=box
        if style!='rim':
            poly([(a*w/2,b*h/2,0) for a,b in corners],[(X,Y),(X,B),(R,B),(R,Y)])
        if style=='ink':continue
        # A rolled steel lip with a dark return and four hexagonal screw heads.
        def metal(v,light):
            poly(v,[(X+.075*(R-X),Y+(.07 if light else .80)*(B-Y))]*len(v))
        def ring(extra,d):
            return [(a*(w/2+extra),b*(h/2+extra),d) for a,b in corners]
        # The support skirt reaches the metal even on the tapered lower panel.
        inner,outer,base=ring(-.001,.0025),ring(.002,.0012),ring(.002,-.012)
        for i in range(4):
            j=(i+1)%4
            metal([outer[i],outer[j],inner[j],inner[i]],i!=1)
            metal([base[i],base[j],outer[j],outer[i]],False)
        for a,b in corners:
            cap=[(a*w*.465+.004*math.cos(q*math.pi/3),b*h*.344+.004*math.sin(q*math.pi/3),.0032) for q in range(6)]
            metal(cap,True)
            for i in range(6):
                j=(i+1)%6
                metal([(*cap[i][:2],0),(*cap[j][:2],0),cap[j],cap[i]],i<3)
    if cid=='curban_gzh_head':
        # Raised twin red forks. Follow the actual nose depth at each station.
        # Arc coordinates follow the same emblem as the side transfer.
        group='body'
        def enamel(verts,dark=False):
            poly(verts,[(4010 if dark else 3980,H+65)]*len(verts),True)
        for sign in (1,-1):
            def point(a,b,delta):
                xx=sign*.000082*(a-500)
                yy=.960-.000082*b
                zz=np.interp(yy,[.875,.89,.905,.93,.96],[4.9736,4.9772,4.9808,4.9851,4.9897])
                return (xx,yy,zz-.024*abs(xx)+delta)
            def edge(level):
                outer,inner=[],[]
                for j in range(13):
                    t=j/12;u=1-t
                    outer.append(point(263*u**3+3*397*u*u*t+3*463*u*t*t+463*t**3,
                                       3*143*u*u*t+3*316*u*t*t+508*t**3,level))
                    inner.append(point(76*u**3+3*224*u*u*t+3*315*u*t*t+315*t**3,
                                       3*143*u*u*t+3*320*u*t*t+508*t**3,level))
                for h0 in (640,775,890,1000):
                    outer.append(point(463,h0,level));inner.append(point(315,h0,level))
                return outer,inner
            a,b=edge(.0034);c0,d0=edge(-.001)
            for j in range(len(a)-1):
                row=[b[j],b[j+1],a[j+1],a[j]]
                enamel(row if sign==1 else row[::-1])
            cap=b+a[::-1];bottom=d0+c0[::-1]
            for j in range(len(cap)):
                row=[bottom[j-1],bottom[j],cap[j],cap[j-1]]
                enamel(row if sign==1 else row[::-1],True)
    out=[p+b''.join(P)+b'\nvt '+t+b''.join(T)+b'\nvn '+n+b''.join(N)]
    for g in groups:
        name=g.split(b'\n',1)[0].decode()
        out.append(g.rstrip()+b''.join(faces.pop(name,[])))
    assert not faces,faces.keys()
    return b'\ng '.join(out)+b'\n'

def build(source,dest):
    if source.resolve()==dest.resolve() or sha(source)!=BASE:
        raise ValueError('Use an unmodified v1.2 MTR4 ZIP and a separate output path')
    db=json.loads((FINE/'detail/identity_tiles.json').read_text())
    catalogue={}
    for series in ('Metro','Urban','Rail'):
        js=(FINE/series/'gallery/catalog.js').read_text().split('=',1)[1]
        for c in json.loads(js.strip().rstrip(';')):catalogue[c['key']]=c
    serial={k:c['number'] for k,c in catalogue.items() if 'number' in c}
    serial.update(power='FXD1-J0056',hxd3d='HXD3D 0189',hxd1d='HXD1D 0133',hxd3c='HXD3C 0204',
                  hxd1='HXD1 0151',hxd2='HXD2 2045',hxd1c='HXD1C 6217',hxd3='HXD3 0426',
                  ss4g='SS4 0968',ss8='SS8 0001',ss9g='SS9 0119',df4b='DF4B 7668',
                  df4d='DF4D 0488',df8b='DF8B 0154',df11='DF11 0109',df11g='DF11G 0052')
    serial.update(cr400af='CR400AF-2007',cr400bf='CR400BF-5001',cr400afz='CR400AF-Z-2251',
                  cr400bfc='CR400BF-C-5162',cr400afa='CR400AF-A-2065',cr400afb='CR400AF-B-2116',
                  cr400bfa='CR400BF-A-5082',cr400bfb='CR400BF-B-5097',cr300af='CR300AF-2004',
                  cr300bf='CR300BF-3008',cr200j='CR200J-2038',crh1a='CRH1A-1025',crh2a='CRH2A-2212',
                  crh2g='CRH2G-2418',crh2e='CRH2E-2121',crh2eng='CRH2E-2463',crh3c='CRH3C-3001',
                  crh5a='CRH5A-5054',crh6a='CRH6A-0616',crh380a='CRH380A-2885',crh380b='CRH380B-5678',
                  crh380cl='CRH380CL-5617',crh380d='CRH380D-1517',tw700t='700T-03',temu1000='TEMU1000-1001',
                  temu2000='TEMU2000-2001',emu3000='EMU3000-3001',emu800='EMU800-801',emu900='EMU900-901',
                  hkm='M-Train',hkq='Q-Train')
    seen=defaultdict(set)
    tmp=dest.with_suffix('.zip.partial')
    from concurrent.futures import ProcessPoolExecutor
    with ZipFile(source) as src, ZipFile(tmp,'w') as dst, ProcessPoolExecutor(3) as pool:
        regs=json.loads(src.read(INDEX))['vehicles']
        changes=layout(src,db)
        model,canonical,car={},{},{}
        for c in regs:
            for typ in ('models','bogie1Models','bogie2Models'):
                m=c[typ][0]
                name,t=path(m['modelResource']),path(m['textureResource'])
                assert model.setdefault(name,t)==t
                if typ=='models':car[c['id']]=canonical.setdefault(name,c['id'])
        assert set(changes)==set(canonical.values()) and len(canonical)==517
        pending={name:pool.submit(paint_atlas,source,name,d,serial) for name,d in db.items()}
        for name in src.namelist():
            data=None if name in db else src.read(name)
            if name=='pack.mcmeta':
                data=data.replace(b'1.2.0','实车精修版'.encode())
            if name in db:
                data,entries=pending.pop(name).result()
                for cid,flags in entries.items():seen[cid].update(flags)
            elif name in model and model[name] in db:
                data=mesh(data,db[model[name]],changes.get(canonical.get(name),[]),canonical.get(name,'_gear'))
            dst.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED,compresslevel=4)
    count=Counter()
    lines=['key\tvehicles\tgraphic\ttype\tplate\tmaker\tmanufacturer']
    for k,c in catalogue.items():
        ids={car[v['id']] for v in c['formation']}
        # Do not count a common coach or shared freight wagon as a locomotive mark.
        own={i for i in ids if i.split('_')[1]==k or (k in ('25g','25k','25t') and i.split('_')[1].endswith(k))} or ids
        nums=[]
        for feature in ['graphic','type','plate','maker']:
            n=sum(feature in seen[i] for i in own)
            count[feature]+=bool(n)
            nums.append(n)
        lines.append('\t'.join(map(str,[k,len(own),*nums,('动力车 中车株机 / 客车 中车浦镇' if k=='cr200j' else MAKERS.get(k,''))])))
    assert len(lines)==171 and count['plate']==170
    tmp.replace(dest)
    dest.with_suffix('.tsv').write_text('\n'.join(lines)+'\n')
    dest.with_suffix('.zip.sha256').write_text(sha(dest)+'  '+dest.name+'\n')
    print(dest, count)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    build(args.input,args.out)
