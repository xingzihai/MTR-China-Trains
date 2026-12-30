"""Measured static panel fits. Never move a door, reference, seat or collision mesh."""
# SPDX-License-Identifier: AGPL-3.0-only
import math
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from detail.identity import L,typefit

# Only touch independent artwork. The live route/destination elements are bbmodels.
DISPLAYS={
    'speed7.png':[((1545,899,1913,965),'小心月台間隙'),((2557,911,2925,977),'請勿倚靠車門')],
    'citymap10.png':[((217,1484,712,1549),'HARBIN METRO'),((2175,1625,2796,1678),'CHANGCHUN RAIL TRANSIT')],
    'citymap11.png':[((1301,1055,1433,1121),'C301'),((3931,1429,4063,1495),'C381'),((1988,1745,2120,1811),'KRTC')]
}

def dot_panel(text,w,h):
    chinese=not text.isascii()
    # Constant pitch LED rows on the physical panel; horizontal dot count
    # follows aspect on the train, not the layout in the PNG.
    ny=24 if chinese else 18
    nx=round(ny*(13.30 if chinese else 15.5 if w>400 else 5.36))
    a=Image.new('RGB',(nx*5,ny*5))
    typefit(a,(9,7,a.width-9,a.height-7),text,'white','tc' if chinese else 'din',1.60)
    val=np.array(a.convert('L').resize((nx,ny),L))/255.
    led=Image.new('RGB',a.size,(18,27,32))
    draw=ImageDraw.Draw(led)
    for i in range(ny):
        for j in range(nx):
            level=val[i,j]**.68
            color=tuple(round(b+level*v) for b,v in zip((38,39,35),(217,144 if chinese else 89,22)))
            draw.ellipse((j*5,i*5,5*j+3,5*i+3),color)
    return led.resize((w,h),L).convert('RGBA')

def resolution(d,W,H):
    # Preserve addresses of all original islands. Re-use a single additional
    # shelf per sheet where possible, and leave room for mip/filter guard pixels.
    margin=d['size'][2]
    moves={}
    d['hd']=moves
    if H+margin+160>4096:return
    rectangles=[]
    for box,*rest in d['print']:
        aspect=rest[3]
        h=113
        w=min(924,max(182,round(aspect*h)))
        rectangles.append((box,w,h))
    for box,k,_ in d['plates']:
        rectangles.append((box or d['new'][k],406,141))
    x,y,line=8,H+margin+8,0
    for box,w,h in sorted(rectangles,key=lambda r:-r[2]):
        if x+w+8>W:
            x,y,line=8,y+line+16,0
        if y+h+8>4096:break
        moves[tuple(box)]=[x,y,x+w,y+h]
        line=max(line,h)
        x+=w+16
    d['size']=(W,H,math.ceil((y+line+8-H)/32)*32)
    assert sum(d['size'][1:])<=4096

def move_uv(raw,size,hd):
    W,H,margin=size
    if not margin:return raw
    uv=np.fromstring(raw.replace(b'\nvt ',b' '),sep=' ').reshape(-1,2)
    xy=uv*[W,-H]+[0,H]
    # Use corners only. Tile interiors, other markings, lights and windows
    # all keep their original subpixel UVs.
    packed=np.rint(xy).astype(np.int64)@[8192,1]
    change={}
    for (l,t,r,b),(x,y,u,v) in hd.items():
        for p,q in [((l,t),(x,y)),((r,t),(u,y)),((r,b),(u,v)),((l,b),(x,v))]:
            change[p[0]*8192+p[1]]=q
    for i in np.flatnonzero(np.isin(packed,list(change))):
        if np.max(abs(xy[i]-np.rint(xy[i])))<.04:xy[i]=change[packed[i]]
    uv=(xy-[0,H+margin])/[W,-H-margin]
    return b'\nvt '.join(b'%.9f %.10f'%p for p in map(tuple,uv))

# Key = top left of a specific printed island on the unmodified archive.
# Fields = outward offset, vertical shift, longitudinal shift, size ratio.
# A signed Z means the same translation on both sides. The offset of a
# symmetric pair next to the two vestibules is handled separately.
# Additional fleet numerals. Measured clearance to the nearest fixed
# surface, leaving a small air gap over curved fairings.
STANDOFFS={
    'cmetro_bj19_head': {(283, 1560): (0, 0, -0.009, 1.0), (1773, 1785): (0, 0, -0.009, 1.0)},
    'cmetro_cc1_head': {(897, 1637): (0, 0, -0.0161, 1.0), (1701, 774): (0, 0, -0.0228, 1.0)},
    'cmetro_cq1_head': {(969, 1700): (0, 0, -0.0253, 1.0)},
    'cmetro_heb1_head': {(363, 1635): (0, 0, -0.011, 1.0)},
    'cmetro_hz19_head': {(523, 1767): (0, 0, -0.0092, 1.0)},
    'cmetro_jn1_head': {(2796, 1640): (0, 0, -0.0135, 1.0)},
    'cmetro_ly1_head': {(7, 1634): (0, 0, -0.0246, 1.0)},
    'cmetro_lz1_head': {(1476, 1631): (0, 0, -0.0156, 1.0)},
    'cmetro_nt1_head': {(671, 1612): (0, 0, -0.0089, 1.0)},
    'cmetro_qd3_head': {(2814, 1731): (0, 0, -0.0206, 1.0)},
    'cmetro_sjz1_head': {(1804, 1665): (0, 0, -0.0244, 1.0)},
    'cmetro_sx1_head': {(1365, 1617): (0, 0, -0.0162, 1.0)},
    'cmetro_tyexp_head': {(409, 1728): (0, 0, -0.0161, 1.0), (2778, 1776): (0, 0, -0.0181, 1.0)},
    'cmetro_tyloc_head': {(683, 1728): (0, 0, -0.0161, 1.0), (3276, 1776): (0, 0, -0.0181, 1.0)},
    'cmetro_wl1_head': {(2267, 1692): (0, 0, -0.0195, 1.0)},
    'curban_bjy_head': {(884, 1512): (0, 0, -0.0449, 1.0)},
    'curban_bs1_head': {(641, 1767): (0, 0, -0.0087, 1.0), (1697, 1983): (0, 0, -0.0184, 1.0)},
    'curban_cdt_head': {(677, 2121): (0, 0, -0.02, 1.0)},
    'curban_cq2_head': {(879, 2113): (0, 0, -0.0139, 1.0)},
    'curban_cq3_head': {(3033, 2113): (0, 0, -0.0093, 1.0)},
    'curban_dhlrt_head': {(1172, 999): (0, 0, -0.0245, 1.0)},
    'curban_gm_head': {(2894, 1267): (0, 0, -0.0153, 1.0), (991, 1102): (0, 0, -0.0201, 1.0)},
    'curban_nh_head': {(2520, 1510): (0, 0, -0.015, 1.0)},
    'curban_red_head': {(598, 1199): (0, 0, -0.0254, 1.0), (1500, 1278): (0, 0, -0.0265, 1.0)},
    'curban_sjt_head': {(3266, 1878): (0, 0, -0.0155, 1.0)},
    'curban_sy_head': {(2273, 1601): (0, 0, -0.0162, 1.0)},
    'curban_sytr_head': {(2270, 1512): (0, 0, -0.0131, 1.0)},
    'curban_tpbr_head': {(3995, 1255): (0, 0, -0.029, 1.0)},
    'curban_tpyel_head': {(2976, 1269): (0, 0, -0.0287, 1.0)},
    'curban_whsky_head': {(1499, 2116): (0, 0, -0.0238, 1.0)},
}

# Additional fleet lettering mounted against the nearest underlying paint.
# The same 54-route end cap is present at both ends in local coordinates.
CLEARANCE={
    'curban_bjx_head':{(1752,1904):(0,0,-.059,1.)},
    'curban_cc54_single':{(730,1604):(0,0,-.039,1.),(2990,1439):(0,0,-.035,1.)},
    'cmetro_bj14_head':{(3081,1785):(0,0,-.014,1.)},
    'cmetro_tyexp_tail':{(409,1728):(0,0,-.016,1.),(2778,1776):(0,0,-.018,1.)},
    'cmetro_fz1_head':{(3801,1644):(-.011,0,0,1.)},
    'cmetro_hkm_head':{(957,2049):(-.022,0,0,1.)},
    'cmetro_hkq_head':{(3452,2013):(-.022,0,0,1.)},
    'cn_df11':{(3879,2355):(-.013,0,0,1.)},
    'cn_df11g':{(3879,2355):(-.010,0,0,1.),(3083,2194):(-.006,0,0,1.)},
    'curban_fhm_head':{(2351,1273):(-.018,0,0,1.)},
}
for key,number in [('cn_ss4g',(2830,2998)),('cn_ss4g_b',(3179,2998))]:
    CLEARANCE[key]={p:(-.014,0,0,1.) for p in ((1638,2152),(7,2037),(2029,1822),(1912,2152),number)}

def settings(cid):
    return {**STANDOFFS.get(cid,{}),**panel_fit(cid),**CLEARANCE.get(cid,{})}

def panel_fit(cid):
    key=cid.split('_')[1]
    if key=='25b':return {(3030,1677):(0,-.047,0,1.)}
    if key=='tw700t':return {(3695,1700):(-.008,0,1.626,1.)}
    if key=='sz11' and cid.endswith('_vip'):return {(1353,1852):(-.003,.124,0,.82)}
    if key=='ss8':return {(3526,2998):(-.001,-.094,0,.91)}
    if key=='hxd1d':return {(2884,1782):(0,0,.123,.885)}
    if key=='hxd1':return {(865,1784):(0,0,.123,.885)}
    # The cab emblems had generous scaffolding offsets for the old
    # faceted shell. Retain a small stand-off at the steepest point.
    front={'cmetro_tp301_head':((7,1848),-.052),'cmetro_tp381_head':((7,1848),-.021),
           'curban_wht_head':((676,1347),-.015),'curban_tpbr_head':((1368,1189),-.031),
           'curban_tpyel_head':((2702,1191),-.026),'curban_khlrt_head':((1213,1263),-.024),
           'curban_csm_head':((1807,1824),-.030)}
    if cid in front:
        box,dz=front[cid]
        return {box:(0,0,dz,1.)}
    sides={'sjt':(1405,1745),'njhx':(457,1350),'njql':(2515,1353),'ha':(339,1405),
           'szu1':(2143,1362),'szu2':(975,1365),'lr1':(2104,1601),'lr5':(874,2114),
           'gzh':(2397,1864),'gzhp':(2855,1263)}
    if key in sides:return {sides[key]:(-.005 if key=='njql' else -.009,0,0,1.)}
    if key in ('crh2e','crh2eng') and '_sleep' in cid:
        return {(2539,2562) if key=='crh2e' else (3917,2441):(-.003,-1.16,-1.255,.88)}
    return {}

def dedup(cid,name,group,xyz):
    # Source duplicated a full width threshold from both sides. The two
    # transverse arms on heritage collectors likewise share the same endpoints.
    old=cid in ('curban_ccold_single','curban_dlold_single') and name=='body'
    step=cid.startswith(('cn_emu800_','cn_emu900_')) and name=='interior'
    if not (old or step):return group
    seen=set()
    lines=group.split(b'\nf ')
    out=[lines[0]]
    for line in lines[1:]:
        if old:
            v=[tuple(np.round(xyz[int(p.split(b'/')[0])-1],5)) for p in line.split()]
            sig=min(tuple(v[j:]+v[:j]) for j in range(3))
        else:sig=line.strip()
        if sig not in seen:out.append(line.rstrip())
        seen.add(sig)
    assert len(lines)-len(out)==(32 if old else 36),(cid,name,len(lines)-len(out))
    return b'\nf '.join(out)

def adjust(cid,p,t,groups,size):
    edits=settings(cid)
    clean=cid.startswith(('cn_emu800_','cn_emu900_')) or cid in ('curban_ccold_single','curban_dlold_single')
    if not clean and not edits:return p,groups
    W,H,_=size
    head,vertices=p.split(b'\nv ',1)
    xyz=np.fromstring(vertices.replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
    if clean:groups=[dedup(cid,g.split(b'\n',1)[0].decode(),g,xyz) for g in groups]
    if not edits:return p,groups
    uv=np.fromstring(t.replace(b'\nvt ',b' '),sep=' ').reshape(-1,2)
    q=np.rint(uv*[W,-H]+[0,H]).astype(int)
    todo=defaultdict(list)
    used=np.zeros(len(xyz),int)
    for g in groups:
        f=np.fromstring(g.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' '),sep=' ',dtype=np.int32).reshape(-1,3,3)-1
        used+=np.bincount(f[:,:,0].ravel(),minlength=len(xyz))
        if not (g.startswith(b'body\n') or g.startswith(b'repeat_body_')):continue
        tex=q[f[:,:,1]]
        lo=tex.min(1);big=(np.ptp(tex,axis=1)>32).all(axis=1)
        for corner in edits:
            for tri in f[big&(lo==corner).all(1)]:
                v=xyz[tri[:,0]]
                axis=0 if np.ptp(v[:,0])<np.ptp(v[:,2]) else 2
                if axis==0 and corner in STANDOFFS.get(cid,{}):continue
                a=v.copy()
                a[:,axis]=np.sign(a[:,axis].mean())
                todo[corner,tuple(a.min(0)),tuple(a.max(0))].extend(tri[:,0])
    lines=vertices.split(b'\nv ')
    for (corner,low,high),indices in todo.items():
        ids,counts=np.unique(indices,return_counts=True)
        assert len(indices)==6 and np.array_equal(counts,used[ids]),(cid,corner,len(ids))
        offset,dy,dz,scale=edits[corner]
        mid=xyz[ids].mean(0)
        if '_sleep' in cid or cid=='curban_cc54_single':dz*=np.sign(mid[2])
        for i in ids:
            new=(xyz[i]-mid)*scale+mid+[np.sign(mid[0])*offset,dy,dz]
            lines[i]=b'%.7f %.7f %.7f'%tuple(new)
    return head+b'\nv '+b'\nv '.join(lines),groups
